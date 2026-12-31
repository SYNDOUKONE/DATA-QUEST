"""Backfill avatar faces.

Revision ID: 0010
Revises: 0009
Create Date: 2026-06-23 00:00:00
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0010"
down_revision: str | None = "0009"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    connection = op.get_bind()
    users = sa.table("users", sa.column("id", sa.Integer), sa.column("avatar", sa.JSON))
    for user_id, avatar in connection.execute(sa.select(users.c.id, users.c.avatar)):
        updated = dict(avatar or {})
        if "face" not in updated:
            updated["face"] = "smile"
            connection.execute(
                sa.update(users).where(users.c.id == user_id).values(avatar=updated)
            )


def downgrade() -> None:
    connection = op.get_bind()
    users = sa.table("users", sa.column("id", sa.Integer), sa.column("avatar", sa.JSON))
    for user_id, avatar in connection.execute(sa.select(users.c.id, users.c.avatar)):
        updated = dict(avatar or {})
        if updated.pop("face", None) is not None:
            connection.execute(
                sa.update(users).where(users.c.id == user_id).values(avatar=updated)
            )
