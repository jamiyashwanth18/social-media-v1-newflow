"""Adds replies (US-016): one row per plain-text reply to a post (AC-038).

Revision ID: 0007
Revises: 0006
"""

import sqlalchemy as sa
from alembic import op

revision: str = "0007"
down_revision: str | None = "0006"
branch_labels: str | None = None
depends_on: str | None = None


def upgrade() -> None:
    op.create_table(
        "replies",
        sa.Column("id", sa.String(36), primary_key=True, nullable=False),
        sa.Column("post_id", sa.String(36), sa.ForeignKey("posts.id"), nullable=False),
        sa.Column("author_id", sa.String(36), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("content", sa.String(280), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_replies_post_id", "replies", ["post_id"])
    op.create_index("ix_replies_author_id", "replies", ["author_id"])


def downgrade() -> None:
    op.drop_index("ix_replies_author_id", table_name="replies")
    op.drop_index("ix_replies_post_id", table_name="replies")
    op.drop_table("replies")
