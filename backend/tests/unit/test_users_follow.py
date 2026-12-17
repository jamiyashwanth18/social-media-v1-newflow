"""US-011: follow another member (backend/app/routers/users.py)."""

from uuid import uuid4

import pytest
from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.auth import USER_ROLE, hash_password
from app.errors import ALREADY_FOLLOWING, CANNOT_FOLLOW_SELF, USER_NOT_FOUND
from app.models import User
from app.routers.users import follow_user, get_profile, unfollow_user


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


def test_ac026_follows_the_member_and_increases_their_follower_count(
    db_session: Session,
) -> None:
    follower = _make_user(db_session)
    target = _make_user(db_session, username="maria_dev")

    response = follow_user(target.id, follower, db_session)

    assert response.followed_user_id == target.id
    profile = get_profile(target.username, db_session)
    assert profile.followers_count == 1


def test_ac026_rejects_a_follow_already_in_place(db_session: Session) -> None:
    follower = _make_user(db_session)
    target = _make_user(db_session, username="maria_dev2")
    follow_user(target.id, follower, db_session)

    with pytest.raises(HTTPException) as excinfo:
        follow_user(target.id, follower, db_session)

    assert excinfo.value.status_code == ALREADY_FOLLOWING.status_code
    profile = get_profile(target.username, db_session)
    assert profile.followers_count == 1


def test_ac026_follow_fails_for_an_unknown_member_id(db_session: Session) -> None:
    follower = _make_user(db_session)

    with pytest.raises(HTTPException) as excinfo:
        follow_user(str(uuid4()), follower, db_session)

    assert excinfo.value.status_code == USER_NOT_FOUND.status_code


def test_ac027_rejects_following_your_own_profile(db_session: Session) -> None:
    member = _make_user(db_session)

    with pytest.raises(HTTPException) as excinfo:
        follow_user(member.id, member, db_session)

    assert excinfo.value.status_code == CANNOT_FOLLOW_SELF.status_code


def test_ac028_unfollows_the_member_and_decreases_their_follower_count(
    db_session: Session,
) -> None:
    follower = _make_user(db_session)
    target = _make_user(db_session, username="maria_dev3")
    follow_user(target.id, follower, db_session)

    result = unfollow_user(target.id, follower, db_session)

    assert result is None
    profile = get_profile(target.username, db_session)
    assert profile.followers_count == 0


def test_ac028_unfollowing_a_member_not_followed_leaves_follower_count_unchanged(
    db_session: Session,
) -> None:
    follower = _make_user(db_session)
    other_follower = _make_user(db_session)
    target = _make_user(db_session, username="maria_dev4")
    follow_user(target.id, other_follower, db_session)

    result = unfollow_user(target.id, follower, db_session)

    assert result is None
    profile = get_profile(target.username, db_session)
    assert profile.followers_count == 1


def test_ac028_unfollow_fails_for_an_unknown_member_id(db_session: Session) -> None:
    follower = _make_user(db_session)

    with pytest.raises(HTTPException) as excinfo:
        unfollow_user(str(uuid4()), follower, db_session)

    assert excinfo.value.status_code == USER_NOT_FOUND.status_code
