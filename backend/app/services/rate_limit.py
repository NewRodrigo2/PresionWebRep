import hashlib
import hmac
import math
from datetime import datetime, timedelta, timezone
from threading import Lock

from fastapi import HTTPException, Request, status
from sqlalchemy import case, delete, func, literal
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from app.core.config import settings
from app.models.seguridad import RateLimitBucket

_cleanup_lock = Lock()
_next_cleanup_at = datetime.min.replace(tzinfo=timezone.utc)
_DENIED_TOKEN_BALANCE = -0.000001


def _client_address(request: Request) -> str:
    return request.client.host if request.client and request.client.host else "unknown"


def _bucket_hash(scope: str, subject: str) -> str:
    message = f"{scope}\0{subject}".encode("utf-8")
    return hmac.new(settings.secret_key.encode("utf-8"), message, hashlib.sha256).hexdigest()


def enforce_rate_limit(
    db: Session,
    request: Request,
    *,
    scope: str,
    subject: str,
    capacity: int,
    refill_seconds: int,
) -> None:
    """Consume one shared PostgreSQL token; limits survive workers and restarts."""
    if capacity < 1 or refill_seconds < 1:
        raise ValueError("El límite y su intervalo deben ser positivos.")

    now = datetime.now(timezone.utc)
    address = _client_address(request)
    key_hash = _bucket_hash(scope, f"{address}\0{subject}")

    global _next_cleanup_at
    if now >= _next_cleanup_at:
        with _cleanup_lock:
            if now >= _next_cleanup_at:
                db.execute(
                    delete(RateLimitBucket).where(
                        RateLimitBucket.actualizado_en < now - timedelta(days=2)
                    )
                )
                _next_cleanup_at = now + timedelta(hours=1)

    statement = insert(RateLimitBucket).values(
        key_hash=key_hash,
        tokens_disponibles=float(capacity - 1),
        actualizado_en=now,
    )
    available = func.least(
        float(capacity),
        RateLimitBucket.tokens_disponibles
        + func.greatest(
            0.0,
            func.extract("epoch", literal(now) - RateLimitBucket.actualizado_en)
            / float(refill_seconds),
        ),
    )
    statement = statement.on_conflict_do_update(
        index_elements=[RateLimitBucket.key_hash],
        set_={
            "tokens_disponibles": case(
                (available >= 1.0, available - 1.0),
                else_=_DENIED_TOKEN_BALANCE,
            ),
            "actualizado_en": now,
        },
    ).returning(RateLimitBucket.tokens_disponibles)
    remaining = float(db.scalar(statement))
    db.commit()

    if remaining < 0:
        retry_after = max(1, math.ceil((1.0 - remaining) * refill_seconds))
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Demasiadas solicitudes. Intenta de nuevo más tarde.",
            headers={"Retry-After": str(retry_after)},
        )


def clear_rate_limit(
    db: Session,
    request: Request,
    *,
    scope: str,
    subject: str,
) -> None:
    key_hash = _bucket_hash(scope, f"{_client_address(request)}\0{subject}")
    db.execute(delete(RateLimitBucket).where(RateLimitBucket.key_hash == key_hash))
    db.commit()
