"""Add customizable profile avatars.

Revision ID: 0008
Revises: 0007
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0008"
down_revision: str | None = "0007"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column("users", sa.Column("avatar", sa.JSON(), nullable=True))
    users = sa.table("users", sa.column("avatar", sa.JSON()))
    op.get_bind().execute(
        users.update().values(avatar={"style": "funny", "color": "violet", "accessory": "none"})
    )
    with op.batch_alter_table("users") as batch_op:
        batch_op.alter_column("avatar", nullable=False)


def downgrade() -> None:
    with op.batch_alter_table("users") as batch_op:
        batch_op.drop_column("avatar")
