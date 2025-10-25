"""photos table

Revision ID: 3c91b8d943dc
Revises: d4946eece315
Create Date: 2025-10-24 12:26:50.026542
"""

from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision: str = "3c91b8d943dc"
down_revision: str | None = "d4946eece315"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "photos",
        sa.Column("id", sa.Integer(), primary_key=True, nullable=False),
        sa.Column("phase_id", sa.Integer(), nullable=False),
        sa.Column("kind", sa.String(length=20), nullable=False),          # e.g. SITE / ELEVATION / etc
        sa.Column("filename", sa.String(length=255), nullable=False),
        sa.Column("created_at", sa.DateTime(), server_default=sa.func.now(), nullable=False),
    )
    # FK optional (uncomment if job_phases table exists in prior revision)
    # op.create_foreign_key("photos_phase_fk", "photos", "job_phases", ["phase_id"], ["id"], ondelete="CASCADE")


def downgrade() -> None:
    op.drop_table("photos")
