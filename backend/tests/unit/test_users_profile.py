"""US-004: public profile and post list logic (backend/app/routers/users.py).
US-006: editing one's own profile (backend/app/routers/account.py).
"""

from datetime import UTC, datetime, timedelta
from uuid import uuid4

import pytest
from fastapi import HTTPException
from pydantic import ValidationError
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.auth import USER_ROLE, hash_password
from app.errors import USER_NOT_FOUND
from app.models import Follow, Post, User
from app.routers.account import update_profile
from app.routers.users import follow_user, get_profile, get_profile_posts, unfollow_user
from app.schemas import ProfileUpdateRequest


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


def test_ac013_shows_follower_count_of_three_and_following_count_of_two(
    db_session: Session,
) -> None:
    member = _make_user(db_session, username="nina_dev")
    followers = [_make_user(db_session) for _ in range(3)]
    followed = [_make_user(db_session) for _ in range(2)]
    for other in followers:
        follow_user(member.id, other, db_session)
    for other in followed:
        follow_user(other.id, member, db_session)

    response = get_profile(member.username, db_session)

    assert response.followers_count == 3
    assert response.following_count == 2


def test_ac013_shows_zero_counts_with_no_relationships(db_session: Session) -> None:
    member = _make_user(db_session, username="zara_q")

    response = get_profile(member.username, db_session)

    assert response.followers_count == 0
    assert response.following_count == 0


def test_ac014_follower_count_reflects_a_new_follow_on_reload(db_session: Session) -> None:
    member = _make_user(db_session, username="reload_target")
    other = _make_user(db_session, username="reload_follower")

    before = get_profile(member.username, db_session)
    assert before.followers_count == 0

    follow_user(member.id, other, db_session)

    after = get_profile(member.username, db_session)
    assert after.followers_count == 1


def test_ac014_counts_are_recomputed_from_current_follow_rows(db_session: Session) -> None:
    member = _make_user(db_session, username="reload_target2")
    other = _make_user(db_session, username="reload_follower2")
    follow = follow_user(member.id, other, db_session)
    assert get_profile(member.username, db_session).followers_count == 1

    # Simulate an unfollow by removing the row directly: the profile recomputes from
    # the follows table rather than from any stored/cached count.
    row = db_session.scalars(
        select(Follow).where(Follow.follower_id == other.id, Follow.followed_id == member.id)
    ).first()
    db_session.delete(row)
    db_session.flush()

    after = get_profile(member.username, db_session)
    assert after.followers_count == 0
    assert follow.followed_user_id == member.id


def test_ac012_profile_endpoints_need_no_sign_in() -> None:
    """AC-012: both routes take no `current_user` dependency, so a logged-out visitor
    reaches the same code a signed-in member does."""
    import inspect

    assert "current_user" not in inspect.signature(get_profile).parameters
    assert "current_user" not in inspect.signature(get_profile_posts).parameters


def test_ac024_profile_is_readable_without_signing_in(db_session: Session) -> None:
    user = _make_user(db_session, username="maria_dev")

    response = get_profile(user.username, db_session)

    assert response.username == "maria_dev"
    assert response.followers_count == 0
    assert response.following_count == 0


def test_ac025_following_a_member_requires_sign_in() -> None:
    import inspect

    assert "current_user" in str(inspect.signature(follow_user).parameters["current"])
    assert "current_user" in str(inspect.signature(unfollow_user).parameters["current"])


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


def test_ac015_updates_display_name_and_bio_and_returns_the_profile(db_session: Session) -> None:
    user = _make_user(db_session, username="jordan_lee", display_name="Jordan Lee")
    body = ProfileUpdateRequest(
        display_name="Jordan L. Lee",
        bio="Full-stack developer, cyclist, and open source contributor.",
    )

    response = update_profile(body, user, db_session)

    assert response.display_name == "Jordan L. Lee"
    assert response.bio == "Full-stack developer, cyclist, and open source contributor."
    assert user.display_name == "Jordan L. Lee"
    assert user.bio == "Full-stack developer, cyclist, and open source contributor."


def test_ac015_updating_only_the_bio_leaves_the_display_name_unchanged(
    db_session: Session,
) -> None:
    user = _make_user(db_session, username="jordan_lee2", display_name="Jordan Lee")
    body = ProfileUpdateRequest(bio="Loves cycling and open source.")

    response = update_profile(body, user, db_session)

    assert response.display_name == "Jordan Lee"
    assert response.bio == "Loves cycling and open source."


def test_ac016_rejects_a_bio_longer_than_the_allowed_length(db_session: Session) -> None:
    user = _make_user(db_session, username="jordan_lee3", bio="Loves cycling and open source.")
    too_long = "Lorem ipsum dolor sit amet " * 40

    with pytest.raises(ValidationError):
        ProfileUpdateRequest(bio=too_long)

    # Nothing was saved: the model never reached the route body.
    assert user.bio == "Loves cycling and open source."
