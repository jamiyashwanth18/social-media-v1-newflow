"""US-017: delete a reply the caller owns (backend/app/routers/replies.py)."""

from datetime import UTC, datetime
from uuid import uuid4

import pytest
from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.auth import USER_ROLE, hash_password
from app.models import Post, Reply, User
from app.routers.posts import list_replies
from app.routers.replies import delete_reply


def _make_user(db_session: Session, **overrides: object) -> User:
    values: dict[str, object] = {
        "id": str(uuid4()),
        "email": f"{uuid4().hex[:8]}@example.com",
        "username": f"user_{uuid4().hex[:8]}",
        "display_name": "Diego Dev",
        "bio": "Reads books about distributed systems.",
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
        "content": "Original launch announcement for my app",
        "is_edited": False,
        "created_at": datetime.now(UTC),
    }
    values.update(overrides)
    post = Post(**values)
    db_session.add(post)
    db_session.flush()
    return post


def _make_reply(db_session: Session, author: User, post: Post, **overrides: object) -> Reply:
    values: dict[str, object] = {
        "id": str(uuid4()),
        "post_id": post.id,
        "author_id": author.id,
        "content": "Great points on this post!",
        "created_at": datetime.now(UTC),
    }
    values.update(overrides)
    reply = Reply(**values)
    db_session.add(reply)
    db_session.flush()
    return reply


def test_ac040_owner_deletes_their_own_reply(db_session: Session) -> None:
    owner = _make_user(db_session)
    post = _make_post(db_session, owner)
    reply = _make_reply(db_session, owner, post)

    result = delete_reply(reply.id, owner, db_session)

    assert result is None
    assert db_session.get(Reply, reply.id) is None


def test_ac040_deleting_an_already_deleted_reply_is_refused(db_session: Session) -> None:
    owner = _make_user(db_session)
    post = _make_post(db_session, owner)
    reply = _make_reply(db_session, owner, post)
    delete_reply(reply.id, owner, db_session)

    with pytest.raises(HTTPException) as exc_info:
        delete_reply(reply.id, owner, db_session)
    assert exc_info.value.status_code == 404


def test_ac040_deleting_an_unknown_reply_is_refused(db_session: Session) -> None:
    owner = _make_user(db_session)

    with pytest.raises(HTTPException) as exc_info:
        delete_reply(str(uuid4()), owner, db_session)
    assert exc_info.value.status_code == 404


def test_ac041_rejects_deleting_another_members_reply(db_session: Session) -> None:
    owner = _make_user(db_session)
    other = _make_user(db_session)
    post = _make_post(db_session, owner)
    reply = _make_reply(db_session, owner, post)

    with pytest.raises(HTTPException) as exc_info:
        delete_reply(reply.id, other, db_session)

    assert exc_info.value.status_code == 403
    assert db_session.get(Reply, reply.id) is not None


def test_ac024_lists_a_posts_replies_without_signing_in(db_session: Session) -> None:
    owner = _make_user(db_session, username="maria_dev")
    post = _make_post(db_session, owner, content="Hello world, excited to join!")
    _make_reply(db_session, owner, post, content="Interesting read!")

    response = list_replies(post.id, db_session, page=1)

    assert [item.text for item in response.items] == ["Interesting read!"]


def test_ac024_replies_listing_needs_no_sign_in() -> None:
    import inspect

    assert "current_user" not in inspect.signature(list_replies).parameters
