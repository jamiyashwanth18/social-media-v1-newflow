"""Sign-in, proved on the test database. Part of the scaffold's test kit.

The `auth_client` fixture (tests/conftest.py) signs in the same way, so a failure here
explains a failure in every test that uses it.

The tests below carry their case IDs (US-002.5: TC-007, TC-009, TC-010, TC-012, TC-014).
"""

import secrets
from datetime import timedelta
from uuid import uuid4

from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.auth import IDLE_TIMEOUT, USER_ROLE, _hash_token, _now, ensure_user
from app.models import UserSession
from app.seed import seed


def test_a_signed_in_user_reads_their_profile(auth_client: TestClient) -> None:
    response = auth_client.get("/auth/me")

    assert response.status_code == 200
    assert response.json()["role"] == USER_ROLE


def test_without_a_token_the_profile_is_refused(client: TestClient) -> None:
    assert client.get("/auth/me").status_code == 401


def _email() -> str:
    """A new address per test: the database may already hold users the app seeded."""
    return f"kit-{uuid4().hex[:12]}@example.com"


def test_a_wrong_password_is_refused(client: TestClient, db_session: Session) -> None:
    email = _email()
    ensure_user(db_session, email=email, password=secrets.token_urlsafe(), role=USER_ROLE)

    response = client.post(
        "/auth/login", json={"email": email, "password": secrets.token_urlsafe()}
    )

    assert response.status_code == 401


def test_the_seed_makes_its_users_once(db_session: Session) -> None:
    settings = {
        "BOOTSTRAP_ADMIN_EMAIL": _email(),
        "BOOTSTRAP_ADMIN_PASSWORD": secrets.token_urlsafe(),
        "SMOKE_TEST_EMAIL": _email(),
        "SMOKE_TEST_PASSWORD": secrets.token_urlsafe(),
    }

    assert seed(db_session, settings) == 2
    assert seed(db_session, settings) == 0


# US-002.5: sign-in, sign-out and idle expiry (AC-004, AC-005, AC-006, AC-007).
#
# The test case sheet's IDs for these five scenarios (TC-007, TC-009, TC-010, TC-012,
# TC-014) superseded an earlier numbering for the same behaviours; the tests below carry
# only the current IDs, so the JUnit report does not mismatch a stale ID to a different
# scenario.


def _mia(db_session: Session, pw: str) -> None:
    """The registered, verified member the cases are written against."""
    ensure_user(
        db_session,
        email="mia.dev@example.com",
        password=pw,
        role=USER_ROLE,
        username="mia_dev",
    )


def test_tc007_correct_credentials_sign_in_and_grant_access(
    client: TestClient, db_session: Session
) -> None:
    pw = "Str0ngPass!1"
    _mia(db_session, pw)

    login = client.post("/auth/login", json={"email": "mia.dev@example.com", "password": pw})

    assert login.status_code == 200, login.text
    token = login.json()["token"]
    assert token

    # LoginResponse (frontend/src/api/openapi.json) carries only the token; the case's
    # claim that the signed-in member is mia_dev is proved, as its own second step says,
    # through GET /auth/me with the returned token.
    client.headers["Authorization"] = f"Bearer {token}"
    member_only = client.get("/auth/me")

    assert member_only.status_code == 200, member_only.text
    assert member_only.json()["username"] == "mia_dev"


def test_tc009_wrong_password_gives_generic_invalid_credentials_error(
    client: TestClient, db_session: Session
) -> None:
    pw = "Str0ngPass!1"
    _mia(db_session, pw)

    response = client.post(
        "/auth/login",
        json={"email": "mia.dev@example.com", "password": "WrongPass1!"},
    )

    assert response.status_code == 401, response.text
    assert "token" not in response.json()
    assert "password" not in response.text.lower()
    assert "email" not in response.text.lower()


def test_tc010_unknown_email_gives_the_same_generic_invalid_credentials_error(
    client: TestClient, db_session: Session
) -> None:
    pw = "Str0ngPass!1"
    _mia(db_session, pw)

    wrong_password = client.post(
        "/auth/login",
        json={"email": "mia.dev@example.com", "password": "WrongPass1!"},
    )
    unknown_email = client.post(
        "/auth/login",
        json={"email": "unknown.visitor@example.com", "password": pw},
    )

    assert wrong_password.status_code == 401, wrong_password.text
    assert unknown_email.status_code == 401, unknown_email.text
    assert "token" not in unknown_email.json()
    assert unknown_email.json() == wrong_password.json()
    assert "unknown.visitor@example.com" not in unknown_email.text


def test_tc012_signing_out_revokes_the_session(client: TestClient, db_session: Session) -> None:
    pw = "Str0ngPass!1"
    _mia(db_session, pw)

    login = client.post("/auth/login", json={"email": "mia.dev@example.com", "password": pw})
    assert login.status_code == 200, login.text
    token = login.json()["token"]
    client.headers["Authorization"] = f"Bearer {token}"

    logout = client.post("/auth/logout")
    assert logout.status_code == 204, logout.text

    me = client.get("/auth/me")
    assert me.status_code == 401, me.text


def test_tc014_session_invalid_after_idle_expiry_period(
    client: TestClient, db_session: Session
) -> None:
    pw = "Str0ngPass!1"
    _mia(db_session, pw)

    login = client.post("/auth/login", json={"email": "mia.dev@example.com", "password": pw})
    assert login.status_code == 200, login.text
    token = login.json()["token"]
    client.headers["Authorization"] = f"Bearer {token}"

    fresh = client.get("/auth/me")
    assert fresh.status_code == 200, fresh.text
    assert fresh.json()["username"] == "mia_dev"

    # Simulate the configured idle period (15 minutes) having elapsed with no further
    # activity, by pushing the session's last-active mark back past IDLE_TIMEOUT, the
    # way the kit's own unit tests do (tests/unit/test_auth.py). The case's 20-minute
    # idle wait is simulated this way rather than slept for real.
    session_row = db_session.scalars(
        select(UserSession).where(UserSession.token_hash == _hash_token(token))
    ).first()
    assert session_row is not None
    session_row.last_active_at = _now() - IDLE_TIMEOUT - timedelta(minutes=1)
    db_session.flush()

    idle = client.get("/auth/me")
    assert idle.status_code == 401, idle.text
