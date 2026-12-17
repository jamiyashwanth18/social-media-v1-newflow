"""US-001: registration logic (backend/app/routers/auth.py), and US-002: sign-in,
sign-out and session validation (backend/app/auth.py).

Calls these functions directly against the test database session (tests/conftest.py's
`db_session`), the same session `ensure_user` and the integration tests use, so these
stay unit tests of the logic rather than a second copy of the HTTP-level tests the
Test Writer owns under tests/integration/.
"""

from datetime import UTC, datetime, timedelta

import pytest
from fastapi import HTTPException
from fastapi.security import HTTPAuthorizationCredentials
from sqlalchemy.orm import Session

from app.auth import (
    USER_ROLE,
    current_user,
    ensure_user,
    issue_session,
    login,
    revoke_session,
    verify_password,
)
from app.errors import (
    ACCOUNT_SUSPENDED,
    EMAIL_OR_USERNAME_TAKEN,
    INVALID_CREDENTIALS,
    NOT_SIGNED_IN,
    WEAK_PASSWORD,
)
from app.models import User, UserSession
from app.routers.auth import _is_strong_password, register
from app.schemas import LoginRequest, RegisterRequest


def _request(**overrides: str) -> RegisterRequest:
    values = {
        "email": "alice.nguyen@example.com",
        "username": "alice_n",
        "display_name": "Alice Nguyen",
        "bio": "Love hiking and coffee.",
        "password": "Str0ngP@ssw0rd!",
    }
    values.update(overrides)
    return RegisterRequest(**values)


def test_ac001_creates_the_account_and_signs_it_in(db_session: Session) -> None:
    response = register(_request(), db_session)

    assert response.user.email == "alice.nguyen@example.com"
    assert response.user.username == "alice_n"
    assert response.user.display_name == "Alice Nguyen"
    assert response.user.bio == "Love hiking and coffee."
    assert response.token


def test_ac001_nfr001_stores_the_password_only_as_a_hash(db_session: Session) -> None:
    response = register(_request(), db_session)

    assert not hasattr(response.user, "password")
    assert not hasattr(response.user, "password_hash")
    stored = db_session.get(User, response.user.id)
    assert stored is not None
    assert stored.password_hash != "Str0ngP@ssw0rd!"
    assert verify_password("Str0ngP@ssw0rd!", stored.password_hash)


def test_ac002_rejects_an_email_already_registered(db_session: Session) -> None:
    register(_request(), db_session)

    with pytest.raises(HTTPException) as excinfo:
        register(_request(username="alice_n2"), db_session)

    assert excinfo.value.status_code == EMAIL_OR_USERNAME_TAKEN.status_code


def test_ac002_rejects_a_username_already_registered(db_session: Session) -> None:
    register(_request(), db_session)

    with pytest.raises(HTTPException) as excinfo:
        register(_request(email="alice.alt@example.com"), db_session)

    assert excinfo.value.status_code == EMAIL_OR_USERNAME_TAKEN.status_code


def test_ac003_nfr002_rejects_a_password_below_minimum_strength(db_session: Session) -> None:
    with pytest.raises(HTTPException) as excinfo:
        register(_request(password="12345"), db_session)

    assert excinfo.value.status_code == WEAK_PASSWORD.status_code


@pytest.mark.parametrize(
    "password",
    ["12345", "short1", "alletters", "12345678"],
)
def test_ac003_strength_rule_rejects_what_it_should(password: str) -> None:
    assert _is_strong_password(password) is False


def test_ac003_strength_rule_accepts_a_good_password() -> None:
    assert _is_strong_password("Str0ngP@ssw0rd!") is True


def test_ac003_rejects_a_blank_required_field() -> None:
    with pytest.raises(ValueError):
        _request(display_name="")


# US-002: sign-in, sign-out and session validation (app/auth.py).

_PASSWORD = "Str0ngP@ssw0rd!"


def _member(db_session: Session, **overrides: object) -> User:
    ensure_user(db_session, email="diego@example.com", password=_PASSWORD, role=USER_ROLE)
    user = db_session.query(User).filter_by(email="diego@example.com").one()
    for key, value in overrides.items():
        setattr(user, key, value)
    db_session.flush()
    return user


def _credentials(token: str) -> HTTPAuthorizationCredentials:
    return HTTPAuthorizationCredentials(scheme="Bearer", credentials=token)


def test_ac004_signs_in_with_correct_credentials(db_session: Session) -> None:
    _member(db_session)

    response = login(LoginRequest(email="diego@example.com", password=_PASSWORD), db_session)

    assert response.user.email == "diego@example.com"
    assert response.token


def test_ac005_rejects_a_wrong_password_with_the_generic_message(db_session: Session) -> None:
    _member(db_session)

    with pytest.raises(HTTPException) as excinfo:
        login(LoginRequest(email="diego@example.com", password="WrongPass1"), db_session)

    assert excinfo.value.status_code == INVALID_CREDENTIALS.status_code
    assert excinfo.value.detail == INVALID_CREDENTIALS.detail


def test_ac005_rejects_an_unknown_email_with_the_same_generic_message(
    db_session: Session,
) -> None:
    with pytest.raises(HTTPException) as excinfo:
        login(LoginRequest(email="unknown@example.com", password=_PASSWORD), db_session)

    assert excinfo.value.status_code == INVALID_CREDENTIALS.status_code
    assert excinfo.value.detail == INVALID_CREDENTIALS.detail


def test_ac051_rejects_a_suspended_account_with_a_message_naming_the_reason(
    db_session: Session,
) -> None:
    _member(db_session, is_suspended=True)

    with pytest.raises(HTTPException) as excinfo:
        login(LoginRequest(email="diego@example.com", password=_PASSWORD), db_session)

    assert excinfo.value.status_code == ACCOUNT_SUSPENDED.status_code
    assert excinfo.value.detail == ACCOUNT_SUSPENDED.detail


def test_ac006_nfr004_logout_revokes_the_session(db_session: Session) -> None:
    user = _member(db_session)
    token = issue_session(db_session, user)
    db_session.commit()

    assert current_user(_credentials(token), db_session).id == user.id

    revoke_session(db_session, token)

    with pytest.raises(HTTPException) as excinfo:
        current_user(_credentials(token), db_session)
    assert excinfo.value.status_code == NOT_SIGNED_IN.status_code


def test_ac007_nfr003_rejects_a_session_idle_beyond_the_configured_expiry(
    db_session: Session,
) -> None:
    user = _member(db_session)
    token = issue_session(db_session, user)
    db_session.commit()

    record = db_session.query(UserSession).filter_by(user_id=user.id).one()
    record.last_seen_at = datetime.now(UTC) - timedelta(minutes=30, seconds=1)
    db_session.commit()

    with pytest.raises(HTTPException) as excinfo:
        current_user(_credentials(token), db_session)
    assert excinfo.value.status_code == NOT_SIGNED_IN.status_code


def test_ac007_accepts_a_session_still_within_the_configured_expiry(
    db_session: Session,
) -> None:
    user = _member(db_session)
    token = issue_session(db_session, user)
    db_session.commit()

    record = db_session.query(UserSession).filter_by(user_id=user.id).one()
    record.last_seen_at = datetime.now(UTC) - timedelta(minutes=29)
    db_session.commit()

    assert current_user(_credentials(token), db_session).id == user.id
