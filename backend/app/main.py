from pathlib import Path
import json
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from .routers.dashboard import router as dashboard_router
from .services import get_dashboard_data

ROOT = Path(__file__).resolve().parents[2]
FRONTEND_SRC = ROOT / "frontend" / "src"

app = FastAPI(title="数据中心运行监控大屏 API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

if FRONTEND_SRC.exists():
    app.mount("/src", StaticFiles(directory=FRONTEND_SRC), name="frontend-src")


@app.get("/")
def root():
    return {"code": 0, "message": "数据中心运行监控大屏 API 正常运行", "dashboard": "/dashboard"}


def bar_rows(items, label_key="hostid", color="#00f5ff"):
    values = [float(i.get("value", 0)) for i in items]
    max_value = max(values or [1])
    rows = []
    for item in items:
        value = float(item.get("value", 0))
        label = item.get(label_key) or item.get("name", "-")
        width = max(4, value / max_value * 100)
        rows.append(
            f"<div class='hbar'><span>{label}</span>"
            f"<div class='hbar-line'><div class='hbar-fill' style='width:{width}%;background:linear-gradient(90deg,{color},#38ef7d)'></div></div>"
            f"<b>{value:.2f}</b></div>"
        )
    return "".join(rows)


def kpi(title, value, unit, icon):
    return (
        f"<div class='kpi-card'><div class='kpi-icon'>{icon}</div><div>"
        f"<div class='kpi-title'>{title}</div><div class='kpi-value'>{value}<span>{unit}</span></div>"
        f"</div></div>"
    )


@app.get("/dashboard", response_class=HTMLResponse)
def dashboard_page():
    d = get_dashboard_data()
    overview = d["overview"]
    status = d["distribution"]["status"]
    locations = d["distribution"]["location"]
    tags = d["distribution"]["tag"][:12]
    metric_types = d["distribution"]["metricType"]
    alarms = d["alarms"]
    max_loc = max([i["value"] for i in locations] or [1])
    loc_bars = "".join(
        f"<div class='bar' style='height:{max(18, i['value'] / max_loc * 170)}px'><span>{i['name']}</span></div>"
        for i in locations
    )
    status_legend = "".join(
        f"<span><i class='dot dot-{idx}'></i>{i['name']} {i['value']}</span>"
        for idx, i in enumerate(status)
    )
    alarm_html = "".join(
        f"<div class='alarm-row'><span class='alarm-level {'danger' if a['level']=='严重' else 'warning' if a['level']=='警告' else 'info'}'>{a['level']}</span>"
        f"<span class='alarm-host'>{a['host']}</span><span class='alarm-msg'>{a['message']}</span></div>"
        for a in alarms
    )
    tag_html = "".join(f"<span class='tag-pill'>{i['name']} · {i['value']}</span>" for i in tags)
    trend_points = d["trends"]["cpu"][-24:]
    max_trend = max(trend_points or [100])
    point_html = " ".join(
        f"{28 + idx * 28},{190 - value / max_trend * 150:.1f}"
        for idx, value in enumerate(trend_points)
    )
    summary = (
        "整体运行优秀，资源负载处于健康区间"
        if overview["healthScore"] >= 85
        else "整体运行稳定，部分资源需要关注"
        if overview["healthScore"] >= 70
        else "存在明显异常，请优先处理高负载主机和磁盘告警"
    )
    html = """
<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>数据中心运行监控大屏</title>
  <link rel="stylesheet" href="/src/styles/dashboard.css">
  <style>
    .viz{height:242px;margin-top:8px}.standalone-title{position:relative;z-index:1;padding-left:12px;color:#dff8ff;font-size:17px;font-weight:700;letter-spacing:1px}.standalone-title:before{content:"";position:absolute;left:0;top:5px;width:4px;height:14px;border-radius:4px;background:#00f5ff;box-shadow:0 0 10px #00f5ff}.bars{display:flex;align-items:end;gap:12px;height:210px;padding:18px 10px 30px}.bar{flex:1;min-width:14px;border-radius:8px 8px 0 0;background:linear-gradient(180deg,#00f5ff,#2f80ff);position:relative}.bar span{position:absolute;bottom:-24px;left:50%;transform:translateX(-50%);font-size:12px;color:#9dc8f7;white-space:nowrap}.hbar{display:grid;grid-template-columns:74px 1fr 48px;align-items:center;gap:8px;margin:8px 0;color:#b9d8ff}.hbar-line{height:12px;border-radius:8px;background:rgba(255,255,255,.08);overflow:hidden}.hbar-fill{height:100%;border-radius:8px}.pie{width:190px;height:190px;margin:20px auto;border-radius:50%;background:conic-gradient(#38ef7d 0 70%,#ffd166 70% 88%,#ff6b6b 88%);display:grid;place-items:center;box-shadow:0 0 36px rgba(0,245,255,.3)}.pie:after{content:"";width:100px;height:100px;border-radius:50%;background:#08213b}.legend{display:flex;justify-content:center;gap:16px;color:#b9d8ff;font-size:13px}.dot{display:inline-block;width:10px;height:10px;border-radius:50%;margin-right:5px}.dot-0{background:#38ef7d}.dot-1{background:#ffd166}.dot-2{background:#ff6b6b}.linechart{width:100%;height:220px}.tag-pill{display:inline-block;margin:6px;padding:6px 10px;border:1px solid rgba(0,245,255,.28);border-radius:14px;color:#c7e8ff;background:rgba(0,245,255,.08)}.kpi-card,.panel{animation:liveGlow 3s ease-in-out infinite alternate}.kpi-icon{animation:iconPulse 1.8s ease-in-out infinite}.hbar-fill,.bar,.health-ring{transition:all .8s ease}@keyframes liveGlow{from{box-shadow:inset 0 0 24px rgba(0,245,255,.08),0 12px 36px rgba(0,0,0,.22)}to{box-shadow:inset 0 0 30px rgba(0,245,255,.16),0 12px 42px rgba(0,245,255,.12)}}@keyframes iconPulse{0%,100%{transform:scale(1)}50%{transform:scale(1.08)}}
  </style>
</head>
<body>
<main class="dashboard-shell">
  <header class="dashboard-header"><div class="header-line"></div><div><h1>数据中心运行监控大屏</h1><p>Data Center Operation Monitoring Dashboard</p></div><div class="time-box"><span>__UPDATED_AT__</span><small>数据更新时间：__UPDATED_AT__</small></div></header>
  <section class="kpi-grid">__KPI_HTML__</section>
  <section class="dashboard-grid">
    <div class="left-column"><div class="panel"><div class="standalone-title">主机运行状态分布</div><div class="viz"><div class="pie"></div><div class="legend">__STATUS_LEGEND__</div></div></div><div class="panel"><div class="standalone-title">机房资源分布</div><div class="viz bars">__LOC_BARS__</div></div></div>
    <div class="center-column"><section class="core-panel panel"><div class="standalone-title">数据中心综合态势</div><div class="core-content"><div class="health-ring"><span>__HEALTH__</span><small>健康评分</small></div><div class="core-stats"><p>样本总量：__SAMPLE_COUNT__</p><p>资源覆盖：CPU / 内存 / 网络 / 负载 / 磁盘</p><p>监控对象：__TOTAL_HOSTS__ 台服务器，__METRIC_COUNT__ 类指标</p><p>运行结论：__SUMMARY__</p></div></div></section><div class="panel"><div class="standalone-title">CPU 使用趋势</div><svg class="linechart" viewBox="0 0 760 220"><polygon points="28,190 __POINT_HTML__ 720,190" fill="rgba(0,245,255,.12)"/><polyline points="__POINT_HTML__" fill="none" stroke="#00f5ff" stroke-width="3"/><text x="28" y="24" fill="#b9d8ff">最近 24 个时间点 CPU 平均使用率趋势</text></svg></div></div>
    <div class="right-column"><div class="panel"><div class="standalone-title">CPU 高负载 Top 10</div><div class="viz">__CPU_RANK__</div></div><section class="panel alarm-panel"><div class="standalone-title">实时告警 / 异常事件</div><div class="alarm-list">__ALARMS__</div></section></div>
  </section>
  <section class="bottom-grid"><div class="panel"><div class="standalone-title">指标类型分布</div><div class="viz">__METRIC_TYPE__</div></div><div class="panel"><div class="standalone-title">磁盘高利用率 Top 10</div><div class="viz">__DISK_RANK__</div></div><div class="panel"><div class="standalone-title">指标标签样本分布</div><div class="viz">__TAGS__</div></div></section>
</main>
<script>
const BASE_DATA = __BASE_DATA__;
let refreshCount = 0;
function jitter(value, range = 1.2) {
  const n = Number(value);
  if (Number.isNaN(n)) return value;
  return Math.max(0, Math.round((n + (Math.random() - 0.5) * range) * 100) / 100);
}
function ensureBadge() {
  let badge = document.getElementById('live-badge');
  if (!badge) {
    badge = document.createElement('div');
    badge.id = 'live-badge';
    badge.style.cssText = 'position:fixed;right:20px;bottom:18px;z-index:99;padding:10px 14px;border:1px solid rgba(0,245,255,.45);border-radius:18px;background:rgba(3,16,31,.82);color:#9ff7ff;box-shadow:0 0 22px rgba(0,245,255,.35);font-size:13px;backdrop-filter:blur(8px)';
    document.body.appendChild(badge);
  }
  return badge;
}
function updateLiveBadge() {
  ensureBadge().textContent = `动态刷新中 · ${new Date().toLocaleTimeString('zh-CN', { hour12:false })} · 第 ${refreshCount} 次`;
}
function animateNumbers() {
  const cards = [...document.querySelectorAll('.kpi-value')];
  if (cards[4]) cards[4].innerHTML = `${jitter(BASE_DATA.overview.avgCpu)}<span>%</span>`;
  if (cards[5]) cards[5].innerHTML = `${jitter(BASE_DATA.overview.avgMemory)}<span>%</span>`;
  if (cards[6]) cards[6].innerHTML = `${jitter(BASE_DATA.overview.avgDisk)}<span>%</span>`;
  document.querySelectorAll('.hbar-fill').forEach((el, idx) => {
    const current = parseFloat(el.style.width || '50');
    const next = Math.max(6, Math.min(100, current + Math.sin(Date.now() / 800 + idx) * 1.8));
    el.style.width = `${next}%`;
  });
}
async function refreshFromApi() {
  refreshCount += 1;
  try {
    const res = await fetch('/api/dashboard/all?ts=' + Date.now());
    const json = await res.json();
    if (json && json.data && json.data.overview) {
      BASE_DATA.overview = json.data.overview;
      BASE_DATA.updatedAt = json.data.updatedAt;
    }
  } catch (e) {
    console.warn('refresh failed', e);
  }
  updateLiveBadge();
}
setInterval(() => {
  const timeBox = document.querySelector('.time-box span');
  if (timeBox) timeBox.textContent = new Date().toLocaleString('zh-CN', { hour12:false });
  updateLiveBadge();
}, 1000);
setInterval(animateNumbers, 1200);
setInterval(refreshFromApi, 5000);
refreshFromApi();
</script>
</body>
</html>
"""
    replacements = {
        "__UPDATED_AT__": d["updatedAt"],
        "__KPI_HTML__": "".join([
            kpi("主机总数", overview["totalHosts"], "台", "H"),
            kpi("在线主机", overview["onlineHosts"], "台", "O"),
            kpi("异常主机", overview["abnormalHosts"], "台", "A"),
            kpi("告警事件", overview["alarmCount"], "条", "W"),
            kpi("平均CPU", overview["avgCpu"], "%", "C"),
            kpi("平均内存", overview["avgMemory"], "%", "M"),
            kpi("平均磁盘", overview["avgDisk"], "%", "D"),
            kpi("健康评分", overview["healthScore"], "分", "S"),
        ]),
        "__STATUS_LEGEND__": status_legend,
        "__LOC_BARS__": loc_bars,
        "__HEALTH__": str(overview["healthScore"]),
        "__SAMPLE_COUNT__": f"{overview['sampleCount']:,}",
        "__TOTAL_HOSTS__": str(overview["totalHosts"]),
        "__METRIC_COUNT__": str(sum(i["value"] for i in metric_types)),
        "__SUMMARY__": summary,
        "__POINT_HTML__": point_html,
        "__CPU_RANK__": bar_rows(d["rankings"]["cpu"], "hostid", "#00f5ff"),
        "__ALARMS__": alarm_html,
        "__METRIC_TYPE__": bar_rows(metric_types, "name", "#00f5ff"),
        "__DISK_RANK__": bar_rows(d["rankings"]["disk"], "hostid", "#ffd166"),
        "__TAGS__": tag_html,
        "__BASE_DATA__": json.dumps(d, ensure_ascii=False),
    }
    for key, value in replacements.items():
        html = html.replace(key, value)
    return HTMLResponse(html)


app.include_router(dashboard_router)
