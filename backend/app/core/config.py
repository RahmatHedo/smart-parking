from zoneinfo import ZoneInfo

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    DATABASE_URL: str = "postgresql://smartparking:smartparking@localhost:5432/smartparking"
    JWT_SECRET: str
    JWT_EXPIRE_JAM: int = 8
    CORS_ORIGINS: list[str] = ["http://localhost:5173"]

    FOTO_DIR: str = "storage/foto"
    FOTO_URL_EXPIRE_MENIT: int = 5

    LOGIN_MAKS_GAGAL: int = 5
    LOGIN_JENDELA_MENIT: int = 15

    TIMEZONE: str = "Asia/Jakarta"

    @property
    def tz(self) -> ZoneInfo:
        return ZoneInfo(self.TIMEZONE)


settings = Settings()
