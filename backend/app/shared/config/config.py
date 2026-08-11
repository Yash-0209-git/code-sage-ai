from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

BASE_DIR = Path(__file__).resolve().parents[3]

class Settings(BaseSettings):
    app_name: str
    app_version: str
    debug: bool
    host: str
    port: int
    database_url: str
    secret_key: str
    access_token_expire_minutes: int

    model_config = SettingsConfigDict(
        env_file=BASE_DIR / ".env",
        extra="ignore",
    )

@lru_cache
def get_settings():
    return Settings()

from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[3]

print("BASE_DIR:", BASE_DIR)
print("ENV PATH:", BASE_DIR / ".env")
print("EXISTS:", (BASE_DIR / ".env").exists())