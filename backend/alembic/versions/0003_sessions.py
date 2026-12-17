"""No-op: superseded by 0004_sessions.py, which already adds `sessions` and
`users.is_suspended`. Left in the chain (instead of removed) because a shared test
database already recorded this revision id; emptied so it does not redo 0004's work.

Revision ID: cba7e22122d3
Revises: 0004
"""

revision: str = "cba7e22122d3"
down_revision: str | None = "0004"
branch_labels: str | None = None
depends_on: str | None = None


def upgrade() -> None:
    pass


def downgrade() -> None:
    pass
