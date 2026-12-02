"""Настройки приложения. Всё читается из переменных окружения с префиксом ILLU_."""
from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="ILLU_", env_file=".env", extra="ignore")

    secret_key: str = "dev-secret-поменяйте-в-проде"
    admin_email: str = "admin@illuminator.games"
    admin_password: str = "admin"

    data_dir: Path = Path("./data")
    allowed_origins: str = "http://localhost:4460,http://127.0.0.1:4460"

    leads_per_hour: int = 20
    token_ttl_hours: int = 72
    max_upload_mb: int = 12
    max_video_mb: int = 80
    max_resume_mb: int = 10

    @property
    def origins(self) -> list[str]:
        return [o.strip() for o in self.allowed_origins.split(",") if o.strip()]

    @property
    def db_path(self) -> Path:
        return self.data_dir / "illuminator.sqlite3"

    @property
    def uploads_dir(self) -> Path:
        return self.data_dir / "uploads"

    @property
    def resumes_dir(self) -> Path:
        """Резюме соискателей лежат отдельно и наружу не раздаются."""
        return self.data_dir / "resumes"


@lru_cache
def get_settings() -> Settings:
    s = Settings()
    for d in (s.data_dir, s.uploads_dir, s.resumes_dir):
        d.mkdir(parents=True, exist_ok=True)
    return s


settings = get_settings()
