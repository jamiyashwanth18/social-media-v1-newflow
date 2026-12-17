"""US-018: in-app notifications for follows, likes and replies
(backend/app/routers/notifications.py, backend/app/routers/users.py,
backend/app/routers/posts.py)."""

from datetime import UTC, datetime
from uuid import uuid4

from sqlalchemy.orm import Session

from app.auth import USER_ROLE, hash_password
from app.models import Post, User
from app.routers.notifications import list_notifications, mark_notifications_read
from app.routers.posts import create_reply, like_post
from app.routers.users import follow_user
from app.schemas import NotificationsMarkReadRequest, ReplyCreateRequest


class _FakeResponse:
    status_code = 201


def _make_user(db_session: Session, **overrides: object) -> User:
    values: dict[str, object] = {
        "id": str(uuid4()),
        "email": f"{uuid4().hex[:8]}@example.com",
        "username": f"user_{uuid4().hex[:8]}",
        "display_name": "Notif Dev",
        "bio": "Tests notifications.",
        "password_hash": hash_password("Str0ngP@ssw0rd!"),
        "role": USER_ROLE,
    }
    values.update(overrides)
    user = User(**values)
    db_session.add(user)
    db_session.flush()
    return user


def _make_post(db_session: Session, author: User, **overrides: object) -> Post:
    values: dict[str, object] = {
        "id": str(uuid4()),
        "author_id": author.id,
        "content": "Testing notifications.",
        "created_at": datetime.now(UTC),
    }
    values.update(overrides)
    post = Post(**values)
    db_session.add(post)
    db_session.flush()
    return post


def test_ac042_following_a_member_creates_a_follow_notification(db_session: Session) -> None:
    follower = _make_user(db_session)
    target = _make_user(db_session)

    follow_user(target.id, follower, db_session)
    result = list_notifications(target, db_session, page=1)

    assert result.unread_count == 1
    assert len(result.items) == 1
    item = result.items[0]
    assert item.type == "follow"
    assert item.actor_username == follower.username
    assert item.post_id is None
    assert item.is_read is False


def test_ac043_liking_a_post_creates_a_like_notification_with_actor_and_post(
    db_session: Session,
) -> None:
    owner = _make_user(db_session)
    liker = _make_user(db_session)
    post = _make_post(db_session, owner)

    like_post(post.id, liker, db_session, _FakeResponse())
    result = list_notifications(owner, db_session, page=1)

    assert result.unread_count == 1
    item = result.items[0]
    assert item.type == "like"
    assert item.actor_username == liker.username
    assert item.post_id == post.id


def test_ac043_replying_to_a_post_creates_a_reply_notification_with_actor_and_post(
    db_session: Session,
) -> None:
    owner = _make_user(db_session)
    replier = _make_user(db_session)
    post = _make_post(db_session, owner)

    create_reply(post.id, ReplyCreateRequest(text="Nice post!"), replier, db_session)
    result = list_notifications(owner, db_session, page=1)

    assert result.unread_count == 1
    item = result.items[0]
    assert item.type == "reply"
    assert item.actor_username == replier.username
    assert item.post_id == post.id


def test_ac042_liking_your_own_post_creates_no_notification(db_session: Session) -> None:
    owner = _make_user(db_session)
    post = _make_post(db_session, owner)

    like_post(post.id, owner, db_session, _FakeResponse())
    result = list_notifications(owner, db_session, page=1)

    assert result.unread_count == 0
    assert result.items == []


def test_ac044_marking_all_unread_notifications_as_read_zeroes_the_unread_count(
    db_session: Session,
) -> None:
    recipient = _make_user(db_session)
    follower = _make_user(db_session)
    follow_user(recipient.id, follower, db_session)
    listed = list_notifications(recipient, db_session, page=1)
    assert listed.unread_count == 1

    read_result = mark_notifications_read(
        NotificationsMarkReadRequest(ids=[listed.items[0].id]), recipient, db_session
    )

    assert read_result.unread_count == 0
    refreshed = list_notifications(recipient, db_session, page=1)
    assert refreshed.unread_count == 0
    assert refreshed.items[0].is_read is True


def test_ac044_marking_one_notification_as_read_leaves_the_other_unread(
    db_session: Session,
) -> None:
    recipient = _make_user(db_session)
    first_follower = _make_user(db_session)
    second_follower = _make_user(db_session)
    follow_user(recipient.id, first_follower, db_session)
    follow_user(recipient.id, second_follower, db_session)
    listed = list_notifications(recipient, db_session, page=1)
    assert listed.unread_count == 2
    to_mark = next(item for item in listed.items if item.actor_username == first_follower.username)

    read_result = mark_notifications_read(
        NotificationsMarkReadRequest(ids=[to_mark.id]), recipient, db_session
    )

    assert read_result.unread_count == 1
    refreshed = list_notifications(recipient, db_session, page=1)
    still_unread = next(
        item for item in refreshed.items if item.actor_username == second_follower.username
    )
    assert still_unread.is_read is False
    marked = next(item for item in refreshed.items if item.id == to_mark.id)
    assert marked.is_read is True
