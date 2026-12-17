"""US-021: remove a reported post and resolve its report (AC-049, NFR-006)."""

from datetime import UTC, datetime
from uuid import uuid4

import pytest
from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.auth import ADMIN_ROLE, USER_ROLE, hash_password
from app.errors import NOT_MODERATOR, POST_NOT_FOUND
from app.models import Post, User
from app.routers.moderation import list_reports, remove_post
from app.routers.posts import report_post
from app.schemas import ReportCreateRequest


def _make_user(db_session: Session, **overrides: object) -> User:
    values: dict[str, object] = {
        "id": str(uuid4()),
        "email": f"{uuid4().hex[:8]}@example.com",
        "username": f"user_{uuid4().hex[:8]}",
        "display_name": "Maria Dev",
        "bio": "Backend engineer and coffee enthusiast.",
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
        "content": "Hello world, excited to join!",
        "created_at": datetime.now(UTC),
    }
    values.update(overrides)
    post = Post(**values)
    db_session.add(post)
    db_session.flush()
    return post


def test_ac049_moderator_removes_a_reported_post_and_resolves_the_report(
    db_session: Session,
) -> None:
    author = _make_user(db_session)
    reporter = _make_user(db_session)
    moderator = _make_user(db_session, role=ADMIN_ROLE)
    post = _make_post(db_session, author)
    report = report_post(
        post.id, ReportCreateRequest(reason="Contains spam links"), reporter, db_session
    )

    response = remove_post(post.id, moderator, db_session)

    assert response.post_id == post.id
    assert response.removed_at is not None
    assert response.report_id == report.id
    assert response.report_resolved is True
    db_session.refresh(post)
    assert post.removed_at is not None


def test_ac049_removal_marks_the_report_resolved_in_the_queue(db_session: Session) -> None:
    author = _make_user(db_session)
    reporter = _make_user(db_session)
    moderator = _make_user(db_session, role=ADMIN_ROLE)
    post = _make_post(db_session, author)
    report_post(post.id, ReportCreateRequest(reason="Contains spam links"), reporter, db_session)

    remove_post(post.id, moderator, db_session)
    response = list_reports(moderator, db_session, page=1)

    matching = [item for item in response.items if item.post_id == post.id]
    assert len(matching) == 1
    assert matching[0].is_resolved is True


def test_ac049_nfr006_a_regular_member_is_refused(db_session: Session) -> None:
    author = _make_user(db_session)
    reporter = _make_user(db_session)
    member = _make_user(db_session)
    post = _make_post(db_session, author)
    report_post(post.id, ReportCreateRequest(reason="Contains spam links"), reporter, db_session)

    with pytest.raises(HTTPException) as excinfo:
        remove_post(post.id, member, db_session)

    assert excinfo.value.status_code == NOT_MODERATOR.status_code
    db_session.refresh(post)
    assert post.removed_at is None


def test_ac049_removing_an_unknown_post_fails(db_session: Session) -> None:
    moderator = _make_user(db_session, role=ADMIN_ROLE)

    with pytest.raises(HTTPException) as excinfo:
        remove_post(str(uuid4()), moderator, db_session)

    assert excinfo.value.status_code == POST_NOT_FOUND.status_code


def test_ac049_removing_an_already_removed_post_stays_idempotent(db_session: Session) -> None:
    author = _make_user(db_session)
    moderator = _make_user(db_session, role=ADMIN_ROLE)
    post = _make_post(db_session, author, removed_at=datetime.now(UTC))

    response = remove_post(post.id, moderator, db_session)

    assert response.post_id == post.id
    assert response.report_id is None
    assert response.report_resolved is False
