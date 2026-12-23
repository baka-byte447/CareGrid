"""Keep private model execution evidence on recommendations and adaptive runs."""
import sqlalchemy as sa
from alembic import op

revision = "d17f230ce681"
down_revision = "c592a16d304e"
branch_labels = depends_on = None

TABLES = ("allocation_recommendations", "surge_simulation_runs")


def upgrade():
    for table in TABLES:
        op.add_column(table, sa.Column("execution", sa.JSON(), nullable=True))


def downgrade():
    for table in reversed(TABLES):
        with op.batch_alter_table(table) as batch:
            batch.drop_column("execution")
