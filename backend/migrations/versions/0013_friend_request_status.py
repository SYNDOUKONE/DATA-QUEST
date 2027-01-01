"""Add friend request statuses.

Revision ID: 0013
Revises: 0012
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0013"
down_revision: str | None = "0012"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column("friendships", sa.Column("status", sa.String(length=20), nullable=True))
    op.get_bind().execute(sa.text("UPDATE friendships SET status = 'accepted' WHERE status IS NULL"))
    with op.batch_alter_table("friendships") as batch_op:
        batch_op.alter_column("status", nullable=False)


def downgrade() -> None:
    with op.batch_alter_table("friendships") as batch_op:
        batch_op.drop_column("status")
