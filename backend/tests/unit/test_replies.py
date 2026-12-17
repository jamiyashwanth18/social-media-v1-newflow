"""US-016: reply to a post with short plain text (backend/app/routers/posts.py)."""

from datetime import UTC, datetime
from uuid import uuid4

import pytest
from fastapi import HTTPException
from pydantic import ValidationError
from sqlalchemy.orm import Session

from app.auth import USER_ROLE, hash_password
from app.models import Post, Reply, User
from app.routers.posts import create_reply, list_replies
from app.schemas import ReplyCreateRequest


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
        "content": "A post worth replying to",
        "is_edited": False,
        "created_at": datetime.now(UTC),
    }
    values.update(overrides)
    post = Post(**values)
    db_session.add(post)
    db_session.flush()
    return post


def test_ac038_publishes_the_reply_with_author_username_and_creation_time(
    db_session: Session,
) -> None:
    author = _make_user(db_session)
    replier = _make_user(db_session)
    post = _make_post(db_session, author)
    body = ReplyCreateRequest(text="Great point, thanks for sharing!")

    response = create_reply(post.id, body, replier, db_session)

    assert response.id
    assert response.text == "Great point, thanks for sharing!"
    assert response.author_username == replier.username
    assert response.published_at is not None

    stored = db_session.get(Reply, response.id)
    assert stored is not None
    assert stored.post_id == post.id
    assert stored.author_id == replier.id
    assert stored.content == "Great point, thanks for sharing!"


def test_ac038_reply_fails_for_an_unknown_post(db_session: Session) -> None:
    replier = _make_user(db_session)
    body = ReplyCreateRequest(text="Nice post!")

    with pytest.raises(HTTPException) as exc_info:
        create_reply(str(uuid4()), body, replier, db_session)
    assert exc_info.value.status_code == 404


def test_ac038_reply_fails_for_a_removed_post(db_session: Session) -> None:
    author = _make_user(db_session)
    replier = _make_user(db_session)
    post = _make_post(db_session, author, removed_at=datetime.now(UTC))
    body = ReplyCreateRequest(text="Nice post!")

    with pytest.raises(HTTPException) as exc_info:
        create_reply(post.id, body, replier, db_session)
    assert exc_info.value.status_code == 404


def test_ac039_rejects_an_empty_reply() -> None:
    with pytest.raises(ValidationError):
        ReplyCreateRequest(text="")


def test_ac039_rejects_a_reply_over_the_character_limit() -> None:
    with pytest.raises(ValidationError):
        ReplyCreateRequest(text="x" * 281)


def test_ac039_accepts_exactly_the_character_limit(db_session: Session) -> None:
    author = _make_user(db_session)
    replier = _make_user(db_session)
    post = _make_post(db_session, author)
    text = "x" * 280
    body = ReplyCreateRequest(text=text)

    response = create_reply(post.id, body, replier, db_session)

    assert response.text == text
    assert len(response.text) == 280


def test_ac038_lists_replies_newest_first_with_username(db_session: Session) -> None:
    author = _make_user(db_session)
    replier_one = _make_user(db_session)
    replier_two = _make_user(db_session)
    post = _make_post(db_session, author)
    create_reply(post.id, ReplyCreateRequest(text="First reply"), replier_one, db_session)
    create_reply(post.id, ReplyCreateRequest(text="Second reply"), replier_two, db_session)

    response = list_replies(post.id, db_session, page=1)

    assert response.page == 1
    assert response.has_more is False
    assert [item.text for item in response.items] == ["Second reply", "First reply"]
    assert response.items[0].author_username == replier_two.username
    assert response.items[1].author_username == replier_one.username


def test_ac038_list_replies_fails_for_an_unknown_post(db_session: Session) -> None:
    with pytest.raises(HTTPException) as exc_info:
        list_replies(str(uuid4()), db_session, page=1)
    assert exc_info.value.status_code == 404


def test_ac038_list_replies_is_empty_when_post_has_none(db_session: Session) -> None:
    author = _make_user(db_session)
    post = _make_post(db_session, author)

    response = list_replies(post.id, db_session, page=1)

    assert response.items == []
    assert response.has_more is False
