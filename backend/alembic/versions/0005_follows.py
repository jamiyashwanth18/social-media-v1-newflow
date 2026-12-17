"""Adds follows (US-011): one row per follower-follows-followed relationship (AC-026).

Revision ID: 0005
Revises: cba7e22122d3
"""

import sqlalchemy as sa
from alembic import op

revision: str = "0005"
down_revision: str | None = "cba7e22122d3"
branch_labels: str | None = None
depends_on: str | None = None


def upgrade() -> None:
    op.create_table(
        "follows",
        sa.Column("id", sa.String(36), primary_key=True, nullable=False),
        sa.Column("follower_id", sa.String(36), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("followed_id", sa.String(36), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.UniqueConstraint("follower_id", "followed_id", name="uq_follows_pair"),
    )
    op.create_index("ix_follows_follower_id", "follows", ["follower_id"])
    op.create_index("ix_follows_followed_id", "follows", ["followed_id"])


def downgrade() -> None:
    op.drop_index("ix_follows_followed_id", table_name="follows")
    op.drop_index("ix_follows_follower_id", table_name="follows")
    op.drop_table("follows")
