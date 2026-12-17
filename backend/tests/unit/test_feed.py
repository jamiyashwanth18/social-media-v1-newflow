"""US-013: the signed-in member's follow-based home feed (backend/app/routers/feed.py)."""

from datetime import UTC, datetime, timedelta
from uuid import uuid4

from sqlalchemy.orm import Session

from app.auth import USER_ROLE, hash_password
from app.models import Follow, Post, User
from app.routers.feed import get_explore_feed, get_home_feed


def _make_user(db_session: Session, **overrides: object) -> User:
    values: dict[str, object] = {
        "id": str(uuid4()),
        "email": f"{uuid4().hex[:8]}@example.com",
        "username": f"user_{uuid4().hex[:8]}",
        "display_name": "Maria Dev",
        "bio": "Backend engineer.",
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


def _follow(db_session: Session, follower: User, followed: User) -> None:
    db_session.add(
        Follow(
            id=str(uuid4()),
            follower_id=follower.id,
            followed_id=followed.id,
            created_at=datetime.now(UTC),
        )
    )
    db_session.flush()


def test_ac029_shows_followed_members_posts_newest_first(db_session: Session) -> None:
    viewer = _make_user(db_session)
    author = _make_user(db_session, username="maria_dev")
    _follow(db_session, viewer, author)
    now = datetime.now(UTC)
    _make_post(db_session, author, "Hello world, excited to join!", now - timedelta(minutes=5))
    _make_post(db_session, author, "Just shipped a new feature.", now)

    response = get_home_feed(viewer, db_session, page=1)

    assert [item.text for item in response.items] == [
        "Just shipped a new feature.",
        "Hello world, excited to join!",
    ]
    assert response.next_page is None


def test_ac029_excludes_posts_from_members_not_followed(db_session: Session) -> None:
    viewer = _make_user(db_session)
    stranger = _make_user(db_session)
    _make_post(db_session, stranger, "Not for you.", datetime.now(UTC))

    response = get_home_feed(viewer, db_session, page=1)

    assert response.items == []


def test_ac030_empty_when_following_nobody(db_session: Session) -> None:
    viewer = _make_user(db_session)

    response = get_home_feed(viewer, db_session, page=1)

    assert response.items == []
    assert response.next_page is None


def test_ac030_empty_when_followed_members_have_no_posts(db_session: Session) -> None:
    viewer = _make_user(db_session)
    author = _make_user(db_session)
    _follow(db_session, viewer, author)

    response = get_home_feed(viewer, db_session, page=1)

    assert response.items == []
    assert response.next_page is None


def test_ac031_first_page_shows_20_posts_with_a_next_page(db_session: Session) -> None:
    viewer = _make_user(db_session)
    author = _make_user(db_session)
    _follow(db_session, viewer, author)
    now = datetime.now(UTC)
    for i in range(25):
        _make_post(db_session, author, f"post {i}", now - timedelta(minutes=i))

    response = get_home_feed(viewer, db_session, page=1)

    assert len(response.items) == 20
    assert response.next_page == 2


def test_ac031_second_page_shows_remaining_posts(db_session: Session) -> None:
    viewer = _make_user(db_session)
    author = _make_user(db_session)
    _follow(db_session, viewer, author)
    now = datetime.now(UTC)
    for i in range(25):
        _make_post(db_session, author, f"post {i}", now - timedelta(minutes=i))

    response = get_home_feed(viewer, db_session, page=2)

    assert len(response.items) == 5
    assert response.next_page is None


def test_feed_excludes_removed_posts(db_session: Session) -> None:
    viewer = _make_user(db_session)
    author = _make_user(db_session)
    _follow(db_session, viewer, author)
    now = datetime.now(UTC)
    kept = _make_post(db_session, author, "Still here.", now)
    removed = _make_post(db_session, author, "Taken down.", now - timedelta(minutes=1))
    removed.removed_at = now
    db_session.flush()

    response = get_home_feed(viewer, db_session, page=1)

    assert [item.id for item in response.items] == [kept.id]


def test_ac032_shows_recent_posts_newest_first_regardless_of_follow(db_session: Session) -> None:
    author_a = _make_user(db_session)
    author_b = _make_user(db_session)
    now = datetime.now(UTC)
    post_a = _make_post(db_session, author_a, "Morning update from A", now - timedelta(minutes=5))
    post_b = _make_post(db_session, author_b, "Afternoon update from B", now)

    response = get_explore_feed(db_session, page=1)

    assert [item.id for item in response.items] == [post_b.id, post_a.id]


def test_ac033_works_for_a_signed_out_caller(db_session: Session) -> None:
    author = _make_user(db_session)
    _make_post(db_session, author, "Public post.", datetime.now(UTC))

    response = get_explore_feed(db_session, page=1)

    assert len(response.items) == 1


def test_ac034_first_page_shows_20_posts_with_a_next_page(db_session: Session) -> None:
    author = _make_user(db_session)
    now = datetime.now(UTC)
    for i in range(25):
        _make_post(db_session, author, f"post {i}", now - timedelta(minutes=i))

    response = get_explore_feed(db_session, page=1)

    assert len(response.items) == 20
    assert response.next_page == 2


def test_ac034_second_page_shows_remaining_posts(db_session: Session) -> None:
    author = _make_user(db_session)
    now = datetime.now(UTC)
    for i in range(25):
        _make_post(db_session, author, f"post {i}", now - timedelta(minutes=i))

    response = get_explore_feed(db_session, page=2)

    assert len(response.items) == 5
    assert response.next_page is None


def test_ac024_explore_feed_needs_no_sign_in() -> None:
    import inspect

    assert "current_user" not in inspect.signature(get_explore_feed).parameters


def test_explore_excludes_removed_posts(db_session: Session) -> None:
    author = _make_user(db_session)
    now = datetime.now(UTC)
    kept = _make_post(db_session, author, "Still here.", now)
    removed = _make_post(db_session, author, "Taken down.", now - timedelta(minutes=1))
    removed.removed_at = now
    db_session.flush()

    response = get_explore_feed(db_session, page=1)

    assert [item.id for item in response.items] == [kept.id]
