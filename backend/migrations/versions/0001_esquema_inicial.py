"""Create initial PresionWeb schema.

Revision ID: 0001_esquema_inicial
Revises:
Create Date: 2026-12-03
"""

from alembic import op
from sqlalchemy import inspect

from app.core.database import Base
import app.models  # noqa: F401 - registra todos los modelos

revision = "0001_esquema_inicial"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    bind = op.get_bind()
    existing = set(inspect(bind).get_table_names()) - {"alembic_version"}
    if existing:
        raise RuntimeError(
            "La base ya contiene tablas sin historial Alembic. No se modificó el esquema; "
            "respalda y reconcilia esa base antes de aplicar la migración inicial."
        )
    Base.metadata.create_all(bind=bind)


def downgrade() -> None:
    raise RuntimeError(
        "La migración inicial no elimina tablas ni datos. Para revertirla, define un plan de respaldo y restauración."
    )
