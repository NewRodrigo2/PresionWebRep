import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parents[2] / ".env", override=False)


@dataclass(frozen=True)
class Settings:
    app_name: str
    app_env: str
    debug: bool
    database_url: str
    secret_key: str
    algorithm: str
    access_token_expire_minutes: int
    webauthn_rp_id: str
    webauthn_origin: str


def _to_bool(value: str | None, default: bool = False) -> bool:
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "si", "sí", "on"}


def get_settings() -> Settings:
    app_env = os.getenv("APP_ENV", "development")
    secret_key = os.getenv("SECRET_KEY", "cambia-esta-clave-secreta-en-produccion")
    database_url = os.getenv("DATABASE_URL")
    if app_env.lower() == "production" and not database_url:
        raise ValueError("DATABASE_URL debe configurarse en producción.")
    if app_env.lower() == "production" and (
        secret_key == "cambia-esta-clave-secreta-en-produccion" or len(secret_key) < 32
    ):
        raise ValueError("En producción SECRET_KEY debe ser una clave aleatoria de al menos 32 caracteres.")
    return Settings(
        app_name=os.getenv("APP_NAME", "PresionWeb"),
        app_env=app_env,
        debug=_to_bool(os.getenv("DEBUG"), default=False),
        database_url=database_url or "postgresql+psycopg2://postgres:postgres@localhost:5432/presionweb",
        secret_key=secret_key,
        algorithm=os.getenv("ALGORITHM", "HS256"),
        access_token_expire_minutes=int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "60")),
        webauthn_rp_id=os.getenv("WEBAUTHN_RP_ID", "localhost"),
        webauthn_origin=os.getenv("WEBAUTHN_ORIGIN", "http://localhost:5500"),
    )


settings = get_settings()
