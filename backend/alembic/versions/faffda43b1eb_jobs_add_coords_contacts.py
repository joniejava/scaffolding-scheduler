"""jobs: add coords & contacts"""

from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision: str = "faffda43b1eb"
down_revision: str = "3c91b8d943dc"
branch_labels = None
depends_on = None

def upgrade() -> None:
    with op.batch_alter_table("jobs") as b:
        b.add_column(sa.Column("latitude", sa.Float(), nullable=True))
        b.add_column(sa.Column("longitude", sa.Float(), nullable=True))
        b.add_column(sa.Column("customer_phone", sa.String(length=64), nullable=True))
        b.add_column(sa.Column("customer_email", sa.String(length=255), nullable=True))
        b.add_column(sa.Column("customer_id", sa.Integer(), nullable=True))
        # (Optionally add a foreign key if you already have a customers table)
        # b.create_foreign_key("fk_jobs_customer_id", "customers", ["customer_id"], ["id"])

def downgrade() -> None:
    with op.batch_alter_table("jobs") as b:
        # If you created an FK above, drop it here first:
        # b.drop_constraint("fk_jobs_customer_id", type_="foreignkey")
        b.drop_column("customer_id")
        b.drop_column("customer_email")
        b.drop_column("customer_phone")
        b.drop_column("longitude")
        b.drop_column("latitude")

