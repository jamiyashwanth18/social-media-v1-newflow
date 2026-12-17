"""Unit tests for US-002.1: POST /auth/logout's revocation and GET /auth/me's idle
expiry (AC-006, AC-007). Uses the shared `db_session` fixture (tests/conftest.py).
"""

from datetime import timedelta
from uuid import uuid4

import pytest
from fastapi import HTTPException
from fastapi.security import HTTPAuthorizationCredentials
from sqlalchemy.orm import Session

from app.auth import (
    IDLE_TIMEOUT,
    USER_ROLE,
    _now,
    current_session,
    current_user,
    ensure_user,
    find_user,
    issue_session,
)
from app.routers.auth import logout
from tests.helpers import strong_password


def _email() -> str:
    return f"session-{uuid4().hex[:12]}@example.com"


def _bearer_credentials(token: str) -> HTTPAuthorizationCredentials:
    return HTTPAuthorizationCredentials(scheme="Bearer", credentials=token)


# AC-006, NFR-004: signing out revokes the session, so the same token can no longer
# reach a member-only page.
def test_ac006_logout_revokes_the_session(db_session: Session) -> None:
    email = _email()
    ensure_user(db_session, email=email, password=strong_password(), role=USER_ROLE)
    user = find_user(db_session, email)
    assert user is not None
    token = issue_session(db_session, user)
    db_session.commit()
    record = current_session(credentials=_bearer_credentials(token), session=db_session)

    logout(record=record, db=db_session)

    assert record.revoked_at is not None
    with pytest.raises(HTTPException) as excinfo:
        current_session(credentials=_bearer_credentials(token), session=db_session)
    assert excinfo.value.status_code == 401


# AC-007, NFR-003: a session idle beyond the configured expiry period is no longer
# valid, so a request with it is refused and must sign in again.
def test_ac007_current_user_refuses_a_session_idle_beyond_the_expiry_period(
    db_session: Session,
) -> None:
    email = _email()
    ensure_user(db_session, email=email, password=strong_password(), role=USER_ROLE)
    user = find_user(db_session, email)
    assert user is not None
    token = issue_session(db_session, user)
    db_session.commit()
    # A fresh session is accepted immediately after login.
    assert current_user(credentials=_bearer_credentials(token), session=db_session).id == user.id

    record = current_session(credentials=_bearer_credentials(token), session=db_session)
    record.last_active_at = _now() - IDLE_TIMEOUT - timedelta(minutes=1)
    db_session.flush()
    db_session.commit()

    with pytest.raises(HTTPException) as excinfo:
        current_session(credentials=_bearer_credentials(token), session=db_session)

    assert excinfo.value.status_code == 401
