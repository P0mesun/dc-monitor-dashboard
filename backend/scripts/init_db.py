from pathlib import Path
import sqlite3
from sqlalchemy import create_engine, text
from sqlalchemy.exc import SQLAlchemyError
import sys

ROOT = Path(__file__).resolve().parents[2]
BACKEND = Path(__file__).resolve().parents[1]
sys.path.append(str(BACKEND))

from app.config import get_settings
from app.database import create_mysql_engine, create_sqlite_engine

SQLITE_SCHEMA = """
CREATE TABLE IF NOT EXISTS host_detail (
  hostid TEXT PRIMARY KEY,
  hostname TEXT,
  owner TEXT,
  model TEXT,
  location1 TEXT,
  location2 TEXT,
  updated_at TEXT DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS mod_detail (
  mod TEXT PRIMARY KEY,
  type TEXT,
  metric_desc TEXT,
  unit TEXT,
  tag TEXT,
  updated_at TEXT DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS pref_tsar (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  ts INTEGER NOT NULL,
  event_time TEXT NOT NULL,
  dt TEXT NOT NULL,
  hour INTEGER NOT NULL,
  minute INTEGER NOT NULL,
  hostid TEXT NOT NULL,
  type TEXT,
  mod TEXT NOT NULL,
  value REAL,
  tag TEXT
);
CREATE TABLE IF NOT EXISTS disk_tsar (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  ts INTEGER NOT NULL,
  event_time TEXT NOT NULL,
  dt TEXT NOT NULL,
  hour INTEGER NOT NULL,
  minute INTEGER NOT NULL,
  hostid TEXT NOT NULL,
  type TEXT,
  mod TEXT NOT NULL,
  value REAL,
  tag TEXT
);
CREATE INDEX IF NOT EXISTS idx_pref_time ON pref_tsar(event_time);
CREATE INDEX IF NOT EXISTS idx_pref_host_mod ON pref_tsar(hostid, mod);
CREATE INDEX IF NOT EXISTS idx_disk_time ON disk_tsar(event_time);
CREATE INDEX IF NOT EXISTS idx_disk_host_mod ON disk_tsar(hostid, mod);
"""


def init_mysql() -> bool:
    settings = get_settings()
    schema_path = BACKEND / "sql" / "schema.sql"
    statements = [s.strip() for s in schema_path.read_text(encoding="utf-8").split(";") if s.strip()]
    try:
        server_engine = create_mysql_engine(database=False)
        with server_engine.begin() as conn:
            conn.execute(text(f"CREATE DATABASE IF NOT EXISTS {settings.mysql_database} DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"))
        db_engine = create_mysql_engine(database=True)
        with db_engine.begin() as conn:
            for statement in statements:
                if statement.upper().startswith("CREATE DATABASE") or statement.upper().startswith("USE "):
                    continue
                conn.execute(text(statement))
        print(f"MySQL 初始化完成: {settings.mysql_database}")
        return True
    except SQLAlchemyError as exc:
        print(f"MySQL 初始化失败，改用 SQLite 兜底: {exc}")
        return False


def init_sqlite() -> None:
    settings = get_settings()
    engine = create_sqlite_engine()
    db_path = engine.url.database
    Path(db_path).parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(db_path)
    try:
        conn.executescript(SQLITE_SCHEMA)
        conn.commit()
        print(f"SQLite 初始化完成: {db_path}")
    finally:
        conn.close()


def main() -> None:
    if not init_mysql():
        init_sqlite()


if __name__ == "__main__":
    main()
