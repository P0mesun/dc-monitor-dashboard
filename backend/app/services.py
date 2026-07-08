from pathlib import Path
import json
import pandas as pd
from sqlalchemy import text
from .database import get_engine

BACKEND = Path(__file__).resolve().parents[1]
MOCK_PATH = BACKEND / "data" / "dashboard_mock.json"


def success(data):
    return {"code": 0, "message": "success", "data": data}


def load_mock() -> dict:
    if MOCK_PATH.exists():
        return json.loads(MOCK_PATH.read_text(encoding="utf-8"))
    return {
        "updatedAt": "暂无数据",
        "overview": {"totalHosts": 0, "onlineHosts": 0, "abnormalHosts": 0, "alarmCount": 0, "avgCpu": 0, "avgMemory": 0, "avgDisk": 0, "healthScore": 100, "sampleCount": 0},
        "trends": {"labels": [], "cpu": [], "disk": []},
        "distribution": {"status": [], "metricType": [], "location": [], "tag": []},
        "rankings": {"cpu": [], "disk": []},
        "alarms": [],
    }


def read_sql(query: str) -> pd.DataFrame:
    engine = get_engine()
    with engine.connect() as conn:
        return pd.read_sql(text(query), conn)


def get_dashboard_data() -> dict:
    try:
        hosts = read_sql("SELECT * FROM host_detail")
        mods = read_sql("SELECT * FROM mod_detail")
        if hosts.empty or mods.empty:
            return load_mock()
        return load_mock()
    except Exception:
        return load_mock()
