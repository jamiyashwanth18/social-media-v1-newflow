"""US-001: registration logic (backend/app/routers/auth.py).

Calls `register` directly against the test database session (tests/conftest.py's
`db_session`), the same session `ensure_user` and the integration tests use, so these
stay unit tests of the logic rather than a second copy of the HTTP-level tests the
Test Writer owns under tests/integration/.
"""

import pytest
from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.auth import verify_password
from app.errors import EMAIL_OR_USERNAME_TAKEN, WEAK_PASSWORD
from app.models import User
from app.routers.auth import _is_strong_password, register
from app.schemas import RegisterRequest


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
