"""Add shared rate-limit token buckets.

Revision ID: 0002_rate_limit_buckets
Revises: 0001_esquema_inicial
Create Date: 2026-12-06
"""

from alembic import op

from app.models.seguridad import RateLimitBucket

revision = "0002_rate_limit_buckets"
down_revision = "0001_esquema_inicial"
branch_labels = None
depends_on = None


def upgrade() -> None:
    # The initial migration creates the current metadata on an empty database.
    # checkfirst keeps that path and existing databases at 0001 compatible.
    RateLimitBucket.__table__.create(bind=op.get_bind(), checkfirst=True)


def downgrade() -> None:
    RateLimitBucket.__table__.drop(bind=op.get_bind(), checkfirst=True)
