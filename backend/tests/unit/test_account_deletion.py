"""US-003: permanently delete a member's account and data (backend/app/routers/account.py)."""

from datetime import UTC, datetime
from uuid import uuid4

import pytest
from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.auth import USER_ROLE, hash_password
from app.errors import DELETION_NOT_CONFIRMED
from app.models import Follow, Post, User, UserSession
from app.routers.account import delete_account
from app.schemas import AccountDeleteRequest


def _make_user(db_session: Session, **overrides: object) -> User:
    values: dict[str, object] = {
        "id": str(uuid4()),
        "email": f"{uuid4().hex[:8]}@example.com",
        "username": f"user_{uuid4().hex[:8]}",
        "display_name": "Elena Vu",
        "bio": "Backend engineer.",
        "password_hash": hash_password("Str0ngP@ssw0rd!"),
        "role": USER_ROLE,
    }
    values.update(overrides)
    user = User(**values)
    db_session.add(user)
    db_session.flush()
    return user


def test_ac008_nfr007_removes_the_account_posts_follows_and_ends_sessions(
    db_session: Session,
) -> None:
    user = _make_user(db_session)
    other = _make_user(db_session)
    db_session.add(
        Post(
            id=str(uuid4()),
            author_id=user.id,
            content="A post by the member being deleted.",
            created_at=datetime.now(UTC),
        )
    )
    db_session.add(
        Follow(
            id=str(uuid4()),
            follower_id=user.id,
            followed_id=other.id,
            created_at=datetime.now(UTC),
        )
    )
    db_session.add(
        Follow(
            id=str(uuid4()),
            follower_id=other.id,
            followed_id=user.id,
            created_at=datetime.now(UTC),
        )
    )
    db_session.add(
        UserSession(
            id=str(uuid4()),
            user_id=user.id,
            token_hash="a" * 64,
            last_seen_at=datetime.now(UTC),
            revoked_at=None,
        )
    )
    db_session.commit()

    result = delete_account(AccountDeleteRequest(confirm=True), user, None, db_session)

    assert result is None
    assert db_session.get(User, user.id) is None
    assert db_session.query(Post).filter_by(author_id=user.id).count() == 0
    assert (
        db_session.query(Follow)
        .filter((Follow.follower_id == user.id) | (Follow.followed_id == user.id))
        .count()
        == 0
    )
    assert db_session.query(UserSession).filter_by(user_id=user.id).count() == 0


def test_ac009_the_deleted_email_can_no_longer_sign_in(db_session: Session) -> None:
    user = _make_user(db_session, email="elena.vu@example.com")
    db_session.commit()

    delete_account(AccountDeleteRequest(confirm=True), user, None, db_session)

    from app.auth import find_user

    assert find_user(db_session, "elena.vu@example.com") is None


def test_ac010_rejects_deletion_without_confirmation_and_leaves_data_unchanged(
    db_session: Session,
) -> None:
    user = _make_user(db_session, display_name="Liam Cruz", bio="Enjoys chess.")
    db_session.commit()

    with pytest.raises(HTTPException) as excinfo:
        delete_account(AccountDeleteRequest(confirm=False), user, None, db_session)

    assert excinfo.value.status_code == DELETION_NOT_CONFIRMED.status_code
    stored = db_session.get(User, user.id)
    assert stored is not None
    assert stored.display_name == "Liam Cruz"
    assert stored.bio == "Enjoys chess."
