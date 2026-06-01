"""add transfer_peer_id to transactions

Revision ID: 003
Revises: 002
Create Date: 2026-05-26
"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision = "003"
down_revision = "002"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.alter_column("transactions", "category_id", nullable=True)
    op.add_column(
        "transactions",
        sa.Column("transfer_peer_id", postgresql.UUID(as_uuid=True), nullable=True),
    )
    op.create_foreign_key(
        "fk_transaction_transfer_peer",
        "transactions",
        "transactions",
        ["transfer_peer_id"],
        ["id"],
        ondelete="SET NULL",
    )
    op.create_index(
        "idx_transactions_transfer_peer",
        "transactions",
        ["transfer_peer_id"],
        postgresql_where=sa.text("transfer_peer_id IS NOT NULL"),
    )


def downgrade() -> None:
    op.drop_index("idx_transactions_transfer_peer", table_name="transactions")
    op.drop_constraint("fk_transaction_transfer_peer", "transactions", type_="foreignkey")
    op.drop_column("transactions", "transfer_peer_id")
    op.alter_column("transactions", "category_id", nullable=False)
