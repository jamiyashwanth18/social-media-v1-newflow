"""Adds the posts table (US-004): a member's public posts, newest first.

Column names follow the approved data model (docs/sdlc/architecture/data-model.md#posts):
`content` is the post's text, `created_at` is its publish time.

Revision ID: 0003
Revises: 0002
"""

import sqlalchemy as sa
from alembic import op

revision: str = "0003"
down_revision: str | None = "0002"
branch_labels: str | None = None
depends_on: str | None = None


def upgrade() -> None:
    op.create_table(
        "posts",
        sa.Column("id", sa.String(36), primary_key=True, nullable=False),
        sa.Column("author_id", sa.String(36), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("content", sa.String(500), nullable=False),
        sa.Column("is_edited", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("removed_at", sa.DateTime(timezone=True), nullable=True),
    )
    # A member's post list is always fetched by author, newest first.
    op.create_index("ix_posts_author_created", "posts", ["author_id", "created_at"])


def downgrade() -> None:
    op.drop_index("ix_posts_author_created", table_name="posts")
    op.drop_table("posts")
