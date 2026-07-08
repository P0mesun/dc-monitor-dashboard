from functools import lru_cache
from pathlib import Path
from dotenv import load_dotenv
import os

BASE_DIR = Path(__file__).resolve().parents[1]
PROJECT_ROOT = BASE_DIR.parent
load_dotenv(BASE_DIR / ".env")


class Settings:
    mysql_host: str = os.getenv("MYSQL_HOST", "127.0.0.1")
    mysql_port: int = int(os.getenv("MYSQL_PORT", "3306"))
    mysql_user: str = os.getenv("MYSQL_USER", "root")
    mysql_password: str = os.getenv("MYSQL_PASSWORD", "")
    mysql_database: str = os.getenv("MYSQL_DATABASE", "dc_monitor")
    database_fallback: str = os.getenv("DATABASE_FALLBACK", "sqlite")
    sqlite_path: str = os.getenv("SQLITE_PATH", "./dc_monitor.db")

    @property
    def mysql_server_url(self) -> str:
        return (
            f"mysql+pymysql://{self.mysql_user}:{self.mysql_password}"
            f"@{self.mysql_host}:{self.mysql_port}/?charset=utf8mb4&connect_timeout=3"
        )

    @property
    def mysql_url(self) -> str:
        return (
            f"mysql+pymysql://{self.mysql_user}:{self.mysql_password}"
            f"@{self.mysql_host}:{self.mysql_port}/{self.mysql_database}?charset=utf8mb4&connect_timeout=3"
        )

    @property
    def sqlite_url(self) -> str:
        path = self.sqlite_path
        if not Path(path).is_absolute():
            path = str(BASE_DIR / path)
        return f"sqlite:///{path}"


@lru_cache
def get_settings() -> Settings:
    return Settings()
