"""Initial tenant-scoped event ledger and current document projection."""
from alembic import op
import sqlalchemy as sa
revision = "0001_initial"
down_revision = None
branch_labels = None
depends_on = None
def upgrade():
    op.create_table("events",
        sa.Column("id", sa.BigInteger, primary_key=True, autoincrement=True),
        sa.Column("company", sa.String(80), nullable=False),
        sa.Column("event_id", sa.String(200), nullable=False),
        sa.Column("document_id", sa.String(200), nullable=False),
        sa.Column("revision", sa.Integer, nullable=False),
        sa.Column("operation", sa.String(20), nullable=False),
        sa.Column("supplier", sa.String(300)),
        sa.Column("visibility", sa.String(20)),
        sa.Column("excerpt", sa.Text),
        sa.Column("payload", sa.JSON, nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.UniqueConstraint("company", "event_id", name="uq_events_company_event"),
        sa.UniqueConstraint("company", "document_id", "revision", name="uq_events_company_document_revision"),
        sa.CheckConstraint("revision > 0", name="ck_events_revision_positive"),
        sa.CheckConstraint("operation IN ('upsert','withdraw')", name="ck_events_operation"),
    )
    op.create_index("ix_events_company_document", "events", ["company", "document_id"])
    op.create_table("documents",
        sa.Column("company", sa.String(80), primary_key=True),
        sa.Column("document_id", sa.String(200), primary_key=True),
        sa.Column("revision", sa.Integer, nullable=False),
        sa.Column("operation", sa.String(20), nullable=False),
        sa.Column("supplier", sa.String(300)),
        sa.Column("visibility", sa.String(20)),
        sa.Column("excerpt", sa.Text),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    op.create_index("ix_documents_supplier", "documents", ["company", "supplier"])
def downgrade():
    op.drop_table("documents")
    op.drop_index("ix_events_company_document", table_name="events")
    op.drop_table("events")
