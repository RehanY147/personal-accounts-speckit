"""add loans table and loan_id to transactions

Revision ID: 004
Revises: 003
Create Date: 2026-05-26
"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision = "004"
down_revision = "003"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "loans",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("borrower_name", sa.String(255), nullable=False),
        sa.Column("account_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("note", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(), server_default=sa.text("now()"), nullable=False),
        sa.ForeignKeyConstraint(["account_id"], ["accounts.id"], name="fk_loans_account_id"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("idx_loans_account_id", "loans", ["account_id"])

    op.add_column(
        "transactions",
        sa.Column("loan_id", postgresql.UUID(as_uuid=True), nullable=True),
    )
    op.create_foreign_key(
        "fk_transactions_loan_id",
        "transactions",
        "loans",
        ["loan_id"],
        ["id"],
        ondelete="CASCADE",
    )
    op.create_index(
        "idx_transactions_loan_id",
        "transactions",
        ["loan_id"],
        postgresql_where=sa.text("loan_id IS NOT NULL"),
    )


def downgrade() -> None:
    op.drop_index("idx_transactions_loan_id", table_name="transactions")
    op.drop_constraint("fk_transactions_loan_id", "transactions", type_="foreignkey")
    op.drop_column("transactions", "loan_id")
    op.drop_index("idx_loans_account_id", table_name="loans")
    op.drop_table("loans")
