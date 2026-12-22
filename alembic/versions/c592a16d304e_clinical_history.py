"""Attribute audit events and track ICU review requests without backfilling history."""
import sqlalchemy as sa
from alembic import op

revision = "c592a16d304e"
down_revision = "b8a1e4d620f3"
branch_labels = depends_on = None

LINKS = {
    "encounter_id": ("encounters", "encounter_id"),
    "actor_id": ("users", "id"),
    "recommendation_id": ("allocation_recommendations", "recommendation_id"),
}


def upgrade():
    with op.batch_alter_table("audit_logs") as batch:
        for field, (table, key) in LINKS.items():
            batch.add_column(sa.Column(field, sa.Integer()))
            batch.create_foreign_key("fk_audit_" + field, table, [field], [key])
        batch.add_column(sa.Column("source", sa.String(20)))
        batch.add_column(sa.Column("reason", sa.Text()))
        batch.create_index("ix_audit_time_id", ["timestamp", "id"])
    op.create_table(
        "icu_transfer_requests",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("encounter_id", sa.Integer(), sa.ForeignKey("encounters.encounter_id"), nullable=False),
        sa.Column("observation_id", sa.Integer(), sa.ForeignKey("telemetry_records.id"), unique=True, nullable=False),
        sa.Column("status", sa.String(20), nullable=False),
        sa.Column("requested_by", sa.Integer(), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("requested_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("acknowledged_by", sa.Integer(), sa.ForeignKey("users.id")),
        sa.Column("acknowledged_at", sa.DateTime(timezone=True)),
        sa.Column("closed_by", sa.Integer(), sa.ForeignKey("users.id")),
        sa.Column("closed_at", sa.DateTime(timezone=True)),
        sa.Column("reason", sa.Text()),
        sa.Column("resolution", sa.String(30)),
    )
    active = sa.text("closed_at IS NULL")
    op.create_index("uq_icu_request_active", "icu_transfer_requests", ["encounter_id"],
                    unique=True, sqlite_where=active, postgresql_where=active)


def downgrade():
    op.drop_table("icu_transfer_requests")
    with op.batch_alter_table("audit_logs") as batch:
        batch.drop_index("ix_audit_time_id")
        for field in LINKS:
            batch.drop_constraint("fk_audit_" + field, type_="foreignkey")
            batch.drop_column(field)
        batch.drop_column("source")
        batch.drop_column("reason")
