from pathlib import Path
import csv
import json
import sqlite3
from collections import defaultdict
from datetime import datetime

ROOT = Path(__file__).resolve().parents[2]
BACKEND = Path(__file__).resolve().parents[1]
DB_PATH = BACKEND / "dc_monitor.db"
OUT_PATH = BACKEND / "data" / "dashboard_mock.json"


def read_rows(name):
    path = ROOT / name
    for encoding in ("utf-8", "gbk", "gb18030"):
        try:
            with path.open("r", encoding=encoding, newline="") as f:
                return list(csv.DictReader(f, delimiter="\t"))
        except UnicodeDecodeError:
            continue
    with path.open("r", encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def parse_metric(row):
    ts = int(float(row["ts"]))
    value = float(row["value"])
    event_time = datetime.fromtimestamp(ts / 1000)
    return {
        "ts": ts,
        "event_time": event_time.strftime("%Y-%m-%d %H:%M:%S"),
        "dt": event_time.strftime("%Y-%m-%d"),
        "hour": event_time.hour,
        "minute": event_time.minute,
        "hostid": row["hostid"],
        "type": row.get("type", ""),
        "mod": row["mod"],
        "value": value,
        "tag": row.get("tag", ""),
    }


def avg(values):
    return round(sum(values) / len(values), 2) if values else 0


def build_payload(hosts, mods, pref, disk):
    host_map = {h["hostid"]: h for h in hosts}
    cpu_by_host = defaultdict(list)
    mem_used = []
    mem_free = []
    disk_util_by_host = defaultdict(list)
    cpu_trend = defaultdict(list)
    disk_trend = defaultdict(list)
    tag_count = defaultdict(int)

    for row in pref:
        tag_count[row["tag"]] += 1
        key = f"{row['dt']} {row['hour']:02d}:00"
        if row["mod"] == "cpu_usage":
            cpu_by_host[row["hostid"]].append(row["value"])
            cpu_trend[key].append(row["value"])
        elif row["mod"] == "mem_used":
            mem_used.append(row["value"])
        elif row["mod"] == "mem_free":
            mem_free.append(row["value"])

    for row in disk:
        tag_count[row["tag"]] += 1
        key = f"{row['dt']} {row['hour']:02d}:00"
        if row["tag"] == "disk_util_percent":
            disk_util_by_host[row["hostid"]].append(row["value"])
            disk_trend[key].append(row["value"])

    cpu_scores = sorted(((hostid, avg(values)) for hostid, values in cpu_by_host.items()), key=lambda x: x[1], reverse=True)
    disk_scores = sorted(((hostid, avg(values)) for hostid, values in disk_util_by_host.items()), key=lambda x: x[1], reverse=True)
    all_cpu = [v for values in cpu_by_host.values() for v in values]
    all_disk = [v for values in disk_util_by_host.values() for v in values]
    avg_cpu = avg(all_cpu)
    avg_disk = avg(all_disk)
    memory_rate = round(sum(mem_used) / (sum(mem_used) + sum(mem_free)) * 100, 2) if mem_used and mem_free else 0

    alarms = []
    for hostid, score in cpu_scores[:10]:
        if score >= 75:
            alarms.append({"level": "严重", "host": hostid, "name": host_map.get(hostid, {}).get("hostname", hostid), "message": f"CPU 平均使用率偏高 {score:.2f}%"})
    for hostid, score in disk_scores[:10]:
        if score >= 80:
            alarms.append({"level": "警告", "host": hostid, "name": host_map.get(hostid, {}).get("hostname", hostid), "message": f"磁盘平均使用率偏高 {score:.2f}%"})
    if not alarms:
        alarms.append({"level": "提示", "host": "ALL", "name": "全局", "message": "当前未发现严重异常，系统运行平稳"})

    status = {"健康": 0, "关注": 0, "告警": 0}
    for _, score in cpu_scores:
        if score < 60:
            status["健康"] += 1
        elif score < 75:
            status["关注"] += 1
        else:
            status["告警"] += 1

    type_count = defaultdict(int)
    for m in mods:
        type_count[m.get("type", "未知")] += 1
    location_count = defaultdict(int)
    for h in hosts:
        location_count[h.get("location1", "未知")] += 1

    labels = sorted(cpu_trend.keys())[-48:]
    alarm_hosts = {a["host"] for a in alarms if a["host"] != "ALL"}
    health = max(0, round(100 - avg_cpu * 0.38 - avg_disk * 0.28 - len(alarm_hosts) * 1.6, 1))

    return {
        "updatedAt": max((r["event_time"] for r in pref + disk), default="暂无数据"),
        "overview": {
            "totalHosts": len(hosts),
            "onlineHosts": len(hosts),
            "abnormalHosts": len(alarm_hosts),
            "alarmCount": len(alarms),
            "avgCpu": avg_cpu,
            "avgMemory": memory_rate,
            "avgDisk": avg_disk,
            "healthScore": health,
            "sampleCount": len(pref) + len(disk),
        },
        "trends": {
            "labels": labels,
            "cpu": [avg(cpu_trend[k]) for k in labels],
            "disk": [avg(disk_trend[k]) for k in labels],
        },
        "distribution": {
            "status": [{"name": k, "value": v} for k, v in status.items()],
            "metricType": [{"name": k, "value": v} for k, v in type_count.items()],
            "location": [{"name": k, "value": v} for k, v in location_count.items()],
            "tag": [{"name": k, "value": v} for k, v in sorted(tag_count.items(), key=lambda x: x[1], reverse=True)],
        },
        "rankings": {
            "cpu": [{"name": host_map.get(h, {}).get("hostname", h), "hostid": h, "value": v} for h, v in cpu_scores[:10]],
            "disk": [{"name": host_map.get(h, {}).get("hostname", h), "hostid": h, "value": v} for h, v in disk_scores[:10]],
        },
        "alarms": alarms,
    }


def write_sqlite(hosts, mods, pref, disk):
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.executescript("""
    DROP TABLE IF EXISTS host_detail;
    DROP TABLE IF EXISTS mod_detail;
    DROP TABLE IF EXISTS pref_tsar;
    DROP TABLE IF EXISTS disk_tsar;
    CREATE TABLE host_detail(hostid TEXT, hostname TEXT, owner TEXT, model TEXT, location1 TEXT, location2 TEXT);
    CREATE TABLE mod_detail(mod TEXT, type TEXT, metric_desc TEXT, unit TEXT, tag TEXT);
    CREATE TABLE pref_tsar(ts INTEGER, event_time TEXT, dt TEXT, hour INTEGER, minute INTEGER, hostid TEXT, type TEXT, mod TEXT, value REAL, tag TEXT);
    CREATE TABLE disk_tsar(ts INTEGER, event_time TEXT, dt TEXT, hour INTEGER, minute INTEGER, hostid TEXT, type TEXT, mod TEXT, value REAL, tag TEXT);
    """)
    cur.executemany("INSERT INTO host_detail VALUES (:hostid,:hostname,:owner,:model,:location1,:location2)", hosts)
    mod_rows = [{"mod": m["mod"], "type": m["type"], "metric_desc": m.get("desc", m.get("metric_desc", "")), "unit": m.get("unit", ""), "tag": m.get("tag", "")} for m in mods]
    cur.executemany("INSERT INTO mod_detail VALUES (:mod,:type,:metric_desc,:unit,:tag)", mod_rows)
    cur.executemany("INSERT INTO pref_tsar VALUES (:ts,:event_time,:dt,:hour,:minute,:hostid,:type,:mod,:value,:tag)", pref)
    cur.executemany("INSERT INTO disk_tsar VALUES (:ts,:event_time,:dt,:hour,:minute,:hostid,:type,:mod,:value,:tag)", disk)
    conn.commit()
    conn.close()


def main():
    hosts = read_rows("host_detail.dat")
    mods = read_rows("mod_detail.dat")
    pref = [parse_metric(r) for r in read_rows("pref_tsar.dat")]
    disk = [parse_metric(r) for r in read_rows("disk_tsar.dat")]
    payload = build_payload(hosts, mods, pref, disk)
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    write_sqlite(hosts, mods, pref, disk)
    print("导入模式: sqlite")
    print(f"host_detail: {len(hosts)} 行")
    print(f"mod_detail: {len(mods)} 行")
    print(f"pref_tsar: {len(pref)} 行")
    print(f"disk_tsar: {len(disk)} 行")
    print(f"大屏兜底数据: {OUT_PATH}")


if __name__ == "__main__":
    main()
