"""US-019: report a post (backend/app/routers/posts.py). US-020: the moderation
report queue (backend/app/routers/moderation.py)."""

from uuid import uuid4

import pytest
from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.auth import ADMIN_ROLE, USER_ROLE, hash_password
from app.errors import NOT_MODERATOR, POST_NOT_FOUND
from app.models import Post, User
from app.routers.moderation import list_reports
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


def test_ac047_moderator_sees_reported_content_reporter_and_reason(db_session: Session) -> None:
    author = _make_user(db_session)
    reporter = _make_user(db_session)
    moderator = _make_user(db_session, role=ADMIN_ROLE)
    post = _make_post(db_session, author, content="Hello world, excited to join!")
    report_post(post.id, ReportCreateRequest(reason="Contains spam links"), reporter, db_session)

    response = list_reports(moderator, db_session, page=1)

    assert response.page == 1
    assert response.has_more is False
    matching = [item for item in response.items if item.post_id == post.id]
    assert len(matching) == 1
    item = matching[0]
    assert item.post_text == "Hello world, excited to join!"
    assert item.reporter_username == reporter.username
    assert item.reason == "Contains spam links"


def test_ac046_duplicate_reports_appear_once_in_the_queue(db_session: Session) -> None:
    author = _make_user(db_session)
    reporter = _make_user(db_session)
    moderator = _make_user(db_session, role=ADMIN_ROLE)
    post = _make_post(db_session, author)
    report_post(post.id, ReportCreateRequest(reason="Contains spam links"), reporter, db_session)
    report_post(post.id, ReportCreateRequest(reason="Still spam"), reporter, db_session)

    response = list_reports(moderator, db_session, page=1)

    matching = [item for item in response.items if item.post_id == post.id]
    assert len(matching) == 1


def test_ac048_nfr006_a_regular_member_is_refused_the_queue(db_session: Session) -> None:
    member = _make_user(db_session)

    with pytest.raises(HTTPException) as excinfo:
        list_reports(member, db_session, page=1)

    assert excinfo.value.status_code == NOT_MODERATOR.status_code
