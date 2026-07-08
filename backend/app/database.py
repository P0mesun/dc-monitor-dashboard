from sqlalchemy import create_engine, text
from sqlalchemy.engine import Engine
from .config import get_settings


def create_mysql_engine(database: bool = True) -> Engine:
    settings = get_settings()
    url = settings.mysql_url if database else settings.mysql_server_url
    return create_engine(url, pool_pre_ping=True, future=True)


def create_sqlite_engine() -> Engine:
    settings = get_settings()
    return create_engine(settings.sqlite_url, future=True)


def get_engine() -> Engine:
    try:
        engine = create_mysql_engine(True)
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        return engine
    except Exception:
        return create_sqlite_engine()
