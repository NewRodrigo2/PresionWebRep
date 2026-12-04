from datetime import datetime, timedelta, timezone
from typing import Any

import jwt
import uuid
from passlib.context import CryptContext

from app.core.config import settings

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def hash_password(password: str) -> str:
    """Genera un hash seguro a partir de una contraseña en texto plano."""
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verifica si una contraseña coincide con su hash guardado."""
    return pwd_context.verify(plain_password, hashed_password)


def create_access_token(
    subject: str,
    rol: str,
    expires_minutes: int | None = None,
    reauth_at: datetime | None = None,
) -> str:
    """Crea un token JWT firmado con el sujeto (usuario_id) y rol."""
    expire_delta = expires_minutes or settings.access_token_expire_minutes
    expire_at = datetime.now(timezone.utc) + timedelta(minutes=expire_delta)

    payload: dict[str, Any] = {
        "sub": subject,
        "rol": rol,
        "exp": expire_at,
        "iat": datetime.now(timezone.utc),
        "jti": str(uuid.uuid4()),
    }
    if reauth_at is not None:
        payload["reauth_at"] = reauth_at
    return jwt.encode(payload, settings.secret_key, algorithm=settings.algorithm)


def decode_access_token(token: str) -> dict[str, Any]:
    """Decodifica y valida un token JWT."""
    return jwt.decode(token, settings.secret_key, algorithms=[settings.algorithm])
