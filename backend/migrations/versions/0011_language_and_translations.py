"""Add language preferences and translated learning content.

Revision ID: 0011
Revises: 0010
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0011"
down_revision: str | None = "0010"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

TRANSLATION_COLUMNS = {
    "schools": "translations",
    "learning_paths": "translations",
    "courses": "translations",
    "modules": "translations",
    "lessons": "content_translations",
    "exercises": "translations",
}


def upgrade() -> None:
    op.add_column("users", sa.Column("language", sa.String(length=2), nullable=True))
    op.get_bind().execute(sa.text("UPDATE users SET language = 'fr' WHERE language IS NULL"))
    with op.batch_alter_table("users") as batch_op:
        batch_op.alter_column("language", nullable=False)

    for table_name, column_name in TRANSLATION_COLUMNS.items():
        op.add_column(table_name, sa.Column(column_name, sa.JSON(), nullable=True))
        op.get_bind().execute(sa.text(f"UPDATE {table_name} SET {column_name} = '{{}}' WHERE {column_name} IS NULL"))
        with op.batch_alter_table(table_name) as batch_op:
            batch_op.alter_column(column_name, nullable=False)


def downgrade() -> None:
    for table_name, column_name in reversed(list(TRANSLATION_COLUMNS.items())):
        with op.batch_alter_table(table_name) as batch_op:
            batch_op.drop_column(column_name)
    with op.batch_alter_table("users") as batch_op:
        batch_op.drop_column("language")
