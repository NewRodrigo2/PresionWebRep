from collections.abc import Callable
from datetime import datetime, timezone

import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.seguridad import SesionRevocada
from app.models.usuario import RolUsuario, Usuario
from app.auth.security import decode_access_token

bearer_scheme = HTTPBearer(auto_error=False)


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    db: Session = Depends(get_db),
) -> Usuario:
    unauthorized = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Autenticación requerida o sesión inválida.",
        headers={"WWW-Authenticate": "Bearer"},
    )
    if credentials is None:
        raise unauthorized
    try:
        claims = decode_access_token(credentials.credentials)
        user_id = int(claims.get("sub", ""))
    except (jwt.PyJWTError, ValueError, TypeError):
        raise unauthorized from None

    jti = claims.get("jti")
    user = db.get(Usuario, user_id)
    if (
        not isinstance(jti, str)
        or db.get(SesionRevocada, jti) is not None
        or user is None
        or not user.activo
        or claims.get("rol") != user.rol.value
    ):
        raise unauthorized
    return user


def require_roles(*roles: RolUsuario) -> Callable:
    def check_role(user: Usuario = Depends(get_current_user)) -> Usuario:
        if user.rol not in roles:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Permiso insuficiente.")
        return user

    return check_role


def require_recent_admin_auth(
    user: Usuario = Depends(require_roles(RolUsuario.ADMIN)),
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
) -> Usuario:
    if credentials is None:
        raise HTTPException(status_code=401, detail="Autenticación requerida.")
    try:
        claims = decode_access_token(credentials.credentials)
        authenticated_at = float(claims.get("reauth_at", 0))
    except (jwt.PyJWTError, TypeError, ValueError):
        authenticated_at = 0
    now = datetime.now(timezone.utc).timestamp()
    if authenticated_at <= 0 or authenticated_at > now or now - authenticated_at > 300:
        raise HTTPException(
            status_code=403,
            detail="Se requiere una reautenticación administrativa reciente.",
        )
    return user


def require_recent_admin_auth(
    user: Usuario = Depends(require_roles(RolUsuario.ADMIN)),
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
) -> Usuario:
    if credentials is None:
        raise HTTPException(status_code=401, detail="Autenticación requerida.")
    try:
        claims = decode_access_token(credentials.credentials)
        authenticated_at = float(claims.get("reauth_at", 0))
    except (jwt.PyJWTError, TypeError, ValueError):
        authenticated_at = 0
    now = datetime.now(timezone.utc).timestamp()
    if authenticated_at <= 0 or authenticated_at > now or now - authenticated_at > 300:
        raise HTTPException(
            status_code=403,
            detail="Se requiere una reautenticación administrativa reciente.",
        )
    return user
