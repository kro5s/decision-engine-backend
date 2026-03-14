"""create users table

Revision ID: 8b2c1a6f1a2d
Revises: f6af8b1f490e
Create Date: 2026-03-13 16:52:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision = "8b2c1a6f1a2d"
down_revision = "f6af8b1f490e"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "users",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column("first_name", sa.String(30), nullable=False),
        sa.Column("last_name", sa.String(30), nullable=False),
        sa.Column("email", sa.String(255), nullable=False),
        sa.Column("provider", sa.String(30), nullable=False),
        sa.Column("provider_user_id", sa.String(255), nullable=False),
        sa.UniqueConstraint(
            "provider",
            "provider_user_id",
            name="uq_user_provider_provider_user_id",
        ),
    )


def downgrade() -> None:
    op.drop_table("users")
