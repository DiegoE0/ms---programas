from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    # Servicio
    SERVICE_NAME: str = "ms-programas"
    SERVICE_CODE: str = "PRG"
    PORT: int = 8005

    # Base de datos
    DATABASE_URL: str

    # JWT
    JWT_SECRET_KEY: str
    JWT_ALGORITHM: str = "HS256"

    # AES-256
    AES_SECRET_KEY: str

    # URLs microservicios
    AUTH_SERVICE_URL: str
    ROLES_SERVICE_URL: str
    USUARIOS_SERVICE_URL: str
    AUDITORIA_SERVICE_URL: str

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


@lru_cache()
def get_settings() -> Settings:
    return Settings()