"""US-019: report a post (backend/app/routers/posts.py)."""

from uuid import uuid4

import pytest
from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.auth import USER_ROLE, hash_password
from app.errors import POST_NOT_FOUND
from app.models import Post, User
from app.routers.posts import report_post
from app.schemas import ReportCreateRequest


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
    from datetime import UTC, datetime

    values: dict[str, object] = {
        "id": str(uuid4()),
        "author_id": author.id,
        "content": "Just shipped a new feature.",
        "created_at": datetime.now(UTC),
    }
    values.update(overrides)
    post = Post(**values)
    db_session.add(post)
    db_session.flush()
    return post


def test_ac045_records_a_report_with_its_reason_and_confirms_it(db_session: Session) -> None:
    author = _make_user(db_session)
    reporter = _make_user(db_session)
    post = _make_post(db_session, author)
    body = ReportCreateRequest(reason="Inappropriate content")

    response = report_post(post.id, body, reporter, db_session)

    assert response.post_id == post.id
    assert response.reason == "Inappropriate content"
    assert response.id


def test_ac045_records_a_report_without_a_reason(db_session: Session) -> None:
    author = _make_user(db_session)
    reporter = _make_user(db_session)
    post = _make_post(db_session, author)
    body = ReportCreateRequest()

    response = report_post(post.id, body, reporter, db_session)

    assert response.post_id == post.id
    assert response.reason is None


def test_ac045_report_fails_for_an_unknown_post_id(db_session: Session) -> None:
    reporter = _make_user(db_session)
    body = ReportCreateRequest(reason="Inappropriate content")

    with pytest.raises(HTTPException) as excinfo:
        report_post(str(uuid4()), body, reporter, db_session)

    assert excinfo.value.status_code == POST_NOT_FOUND.status_code


def test_ac046_reporting_the_same_post_again_does_not_duplicate_it(db_session: Session) -> None:
    author = _make_user(db_session)
    reporter = _make_user(db_session)
    post = _make_post(db_session, author)

    first = report_post(post.id, ReportCreateRequest(reason="Spam"), reporter, db_session)
    second = report_post(
        post.id, ReportCreateRequest(reason="Something else"), reporter, db_session
    )

    assert second.id == first.id
    assert second.reason == first.reason
