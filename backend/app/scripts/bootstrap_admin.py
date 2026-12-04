"""One-time creation of the first administrator from environment variables."""

import os

from sqlalchemy import func, select

from app.auth.security import hash_password
from app.core.database import SessionLocal
from app.models.usuario import RolUsuario, Usuario
from app.services.auditoria import registrar_evento


def main() -> None:
    name = os.getenv("BOOTSTRAP_ADMIN_NAME", "").strip()
    surname = os.getenv("BOOTSTRAP_ADMIN_LAST_NAME", "").strip()
    email = os.getenv("BOOTSTRAP_ADMIN_EMAIL", "").strip().lower()
    password = os.getenv("BOOTSTRAP_ADMIN_PASSWORD", "")
    if not name or not surname or not email or len(password) < 8:
        raise SystemExit(
            "Define BOOTSTRAP_ADMIN_NAME, BOOTSTRAP_ADMIN_LAST_NAME, BOOTSTRAP_ADMIN_EMAIL y "
            "BOOTSTRAP_ADMIN_PASSWORD (mínimo 8 caracteres) para crear el administrador inicial."
        )

    with SessionLocal() as db:
        existing_admin = db.scalar(
            select(Usuario.id).where(Usuario.rol == RolUsuario.ADMIN).limit(1)
        )
        if existing_admin:
            raise SystemExit("Ya existe un administrador; no se modificó ninguna cuenta.")
        duplicate_email = db.scalar(
            select(Usuario.id).where(func.lower(Usuario.correo) == email)
        )
        if duplicate_email:
            raise SystemExit("El correo ya pertenece a otra cuenta; no se modificó ninguna cuenta.")
        user = Usuario(
            rol=RolUsuario.ADMIN,
            nombre=name,
            apellidos=surname,
            correo=email,
            password_hash=hash_password(password),
            activo=True,
        )
        db.add(user)
        db.flush()
        registrar_evento(
            db,
            actor=user,
            accion="ADMIN_INICIAL_CREADO",
            recurso="usuario",
            recurso_id=str(user.id),
        )
        db.commit()
    print("Administrador inicial creado.")


if __name__ == "__main__":
    main()
