"""US-021: remove a reported post and resolve its report (AC-049, NFR-006)."""

from datetime import UTC, datetime
from uuid import uuid4

import pytest
from fastapi import HTTPException
from fastapi.security import HTTPAuthorizationCredentials
from sqlalchemy.orm import Session

from app.auth import ADMIN_ROLE, USER_ROLE, current_user, hash_password, issue_session, login
from app.errors import (
    ACCOUNT_SUSPENDED,
    NOT_MODERATOR,
    NOT_SIGNED_IN,
    POST_NOT_FOUND,
    USER_NOT_FOUND,
)
from app.models import Post, User
from app.routers.moderation import list_reports, remove_post, suspend_user
from app.routers.posts import report_post
from app.schemas import LoginRequest, ReportCreateRequest, SuspendRequest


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


# US-022: suspend an account (AC-050, AC-051).

_SUSPEND_PASSWORD = "Str0ngP@ssw0rd!"


def _credentials(token: str) -> HTTPAuthorizationCredentials:
    return HTTPAuthorizationCredentials(scheme="Bearer", credentials=token)


def test_ac050_suspending_an_account_ends_its_active_session(db_session: Session) -> None:
    moderator = _make_user(db_session, role=ADMIN_ROLE)
    member = _make_user(db_session, password_hash=hash_password(_SUSPEND_PASSWORD))
    token = issue_session(db_session, member)
    db_session.commit()
    assert current_user(_credentials(token), db_session).id == member.id

    response = suspend_user(member.id, SuspendRequest(), moderator, db_session)

    assert response.user_id == member.id
    assert response.is_suspended is True
    db_session.refresh(member)
    assert member.is_suspended is True
    with pytest.raises(HTTPException) as excinfo:
        current_user(_credentials(token), db_session)
    assert excinfo.value.status_code == NOT_SIGNED_IN.status_code


def test_ac051_a_suspended_member_cannot_sign_in(db_session: Session) -> None:
    moderator = _make_user(db_session, role=ADMIN_ROLE)
    member = _make_user(db_session, password_hash=hash_password(_SUSPEND_PASSWORD))

    suspend_user(member.id, SuspendRequest(), moderator, db_session)

    with pytest.raises(HTTPException) as excinfo:
        login(LoginRequest(email=member.email, password=_SUSPEND_PASSWORD), db_session)
    assert excinfo.value.status_code == ACCOUNT_SUSPENDED.status_code
    assert excinfo.value.detail == ACCOUNT_SUSPENDED.detail


def test_ac050_ac051_lifting_a_suspension_restores_sign_in(db_session: Session) -> None:
    moderator = _make_user(db_session, role=ADMIN_ROLE)
    member = _make_user(db_session, password_hash=hash_password(_SUSPEND_PASSWORD))
    suspend_user(member.id, SuspendRequest(), moderator, db_session)

    response = suspend_user(member.id, SuspendRequest(lift=True), moderator, db_session)

    assert response.is_suspended is False
    db_session.refresh(member)
    assert member.is_suspended is False
    login_response = login(LoginRequest(email=member.email, password=_SUSPEND_PASSWORD), db_session)
    assert login_response.token


def test_ac050_nfr006_a_regular_member_cannot_suspend_an_account(db_session: Session) -> None:
    member = _make_user(db_session)
    target = _make_user(db_session)

    with pytest.raises(HTTPException) as excinfo:
        suspend_user(target.id, SuspendRequest(), member, db_session)

    assert excinfo.value.status_code == NOT_MODERATOR.status_code
    db_session.refresh(target)
    assert target.is_suspended is False


def test_ac050_suspending_an_unknown_account_is_refused(db_session: Session) -> None:
    moderator = _make_user(db_session, role=ADMIN_ROLE)

    with pytest.raises(HTTPException) as excinfo:
        suspend_user(str(uuid4()), SuspendRequest(), moderator, db_session)

    assert excinfo.value.status_code == USER_NOT_FOUND.status_code
