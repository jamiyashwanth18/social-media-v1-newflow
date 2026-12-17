"""US-004: public profile and post list logic (backend/app/routers/users.py)."""

from datetime import UTC, datetime, timedelta
from uuid import uuid4

import pytest
from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.auth import USER_ROLE, hash_password
from app.errors import USER_NOT_FOUND
from app.models import Post, User
from app.routers.users import get_profile, get_profile_posts


def _make_user(db_session: Session, **overrides: object) -> User:
    values: dict[str, object] = {
        "id": str(uuid4()),
        "email": f"{uuid4().hex[:8]}@example.com",
        "username": f"user_{uuid4().hex[:8]}",
        "display_name": "Maria Dev",
        "bio": "Backend engineer and coffee enthusiast, building APIs by day.",
        "password_hash": hash_password("Str0ngP@ssw0rd!"),
        "role": USER_ROLE,
    }
    values.update(overrides)
    user = User(**values)
    db_session.add(user)
    db_session.flush()
    return user


def _make_post(db_session: Session, author: User, content: str, published_at: datetime) -> Post:
    post = Post(id=str(uuid4()), author_id=author.id, content=content, created_at=published_at)
    db_session.add(post)
    db_session.flush()
    return post


def test_ac011_returns_username_display_name_and_bio(db_session: Session) -> None:
    user = _make_user(db_session, username="maria_dev")

    response = get_profile(user.username, db_session)

    assert response.username == "maria_dev"
    assert response.display_name == "Maria Dev"
    assert response.bio == "Backend engineer and coffee enthusiast, building APIs by day."


def test_ac011_profile_lookup_fails_for_unknown_username(db_session: Session) -> None:
    with pytest.raises(HTTPException) as excinfo:
        get_profile("ghost_user_404", db_session)

    assert excinfo.value.status_code == USER_NOT_FOUND.status_code


def test_ac011_lists_posts_newest_first(db_session: Session) -> None:
    user = _make_user(db_session, username="maria_dev2")
    now = datetime.now(UTC)
    _make_post(db_session, user, "Hello world, excited to join!", now - timedelta(minutes=5))
    _make_post(db_session, user, "Just shipped a new feature.", now)

    response = get_profile_posts(user.username, db_session, page=1)

    assert [item.text for item in response.items] == [
        "Just shipped a new feature.",
        "Hello world, excited to join!",
    ]
    assert response.page == 1
    assert response.has_more is False


def test_ac011_posts_lookup_fails_for_unknown_username(db_session: Session) -> None:
    with pytest.raises(HTTPException) as excinfo:
        get_profile_posts("ghost_user_404", db_session, page=1)

    assert excinfo.value.status_code == USER_NOT_FOUND.status_code


def test_ac011_excludes_removed_posts(db_session: Session) -> None:
    user = _make_user(db_session, username="maria_dev3")
    now = datetime.now(UTC)
    kept = _make_post(db_session, user, "Still here.", now)
    removed = _make_post(db_session, user, "Taken down.", now - timedelta(minutes=1))
    removed.removed_at = now
    db_session.flush()

    response = get_profile_posts(user.username, db_session, page=1)

    assert [item.id for item in response.items] == [kept.id]


def test_ac012_profile_endpoints_need_no_sign_in() -> None:
    """AC-012: both routes take no `current_user` dependency, so a logged-out visitor
    reaches the same code a signed-in member does."""
    import inspect

    assert "current_user" not in inspect.signature(get_profile).parameters
    assert "current_user" not in inspect.signature(get_profile_posts).parameters


def test_pagination_reports_has_more_on_a_second_page(db_session: Session) -> None:
    user = _make_user(db_session, username="maria_dev4")
    now = datetime.now(UTC)
    for i in range(25):
        _make_post(db_session, user, f"post {i}", now - timedelta(minutes=i))

    first_page = get_profile_posts(user.username, db_session, page=1)
    second_page = get_profile_posts(user.username, db_session, page=2)

    assert len(first_page.items) == 20
    assert first_page.has_more is True
    assert len(second_page.items) == 5
    assert second_page.has_more is False
