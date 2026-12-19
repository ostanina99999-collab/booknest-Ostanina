"""Частичный индекс для подсчёта выданных экземпляров книги (неделя 15)."""

from alembic import op

revision = "0003"
down_revision = "0002"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute("CREATE INDEX idx_loans_active_book ON loans (book_id) WHERE returned_at IS NULL")


def downgrade() -> None:
    op.drop_index("idx_loans_active_book", table_name="loans")
