"""Sign-in, sign-out and session expiry, proved on the test database.

The `auth_client` fixture (tests/conftest.py) signs in the same way, so a failure here
explains a failure in every test that uses it.

The tests below carry their case IDs (US-002.3: TC-008, TC-010, TC-011, TC-014, TC-016).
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
from tests.helpers import strong_password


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


# US-002.3: sign-in, sign-out and idle expiry (AC-004, AC-005, AC-006, AC-007).


def test_tc008_sign_in_with_correct_email_and_password_succeeds(
    client: TestClient, db_session: Session
) -> None:
    pw = strong_password()
    ensure_user(
        db_session,
        email="mina@example.com",
        password=pw,
        role=USER_ROLE,
        username="mina2002",
    )

    login = client.post("/auth/login", json={"email": "mina@example.com", "password": pw})

    assert login.status_code == 200, login.text
    body = login.json()
    assert body["user"]["email"] == "mina@example.com"
    tok = body["token"]
    assert tok

    # The returned session token can be used to successfully call member-only endpoints.
    client.headers["Authorization"] = f"Bearer {tok}"
    member_only = client.get("/auth/me")

    assert member_only.status_code == 200, member_only.text
    assert member_only.json()["email"] == "mina@example.com"


def test_tc010_sign_in_fails_with_correct_email_but_wrong_password(
    client: TestClient, db_session: Session
) -> None:
    pw = strong_password()
    ensure_user(
        db_session,
        email="mina@example.com",
        password=pw,
        role=USER_ROLE,
        username="mina2002",
    )

    response = client.post(
        "/auth/login",
        json={"email": "mina@example.com", "password": "WrongPass1!"},
    )

    assert response.status_code == 401, response.text
    body = response.json()
    assert "token" not in body
    assert "password" not in response.text.lower()
    assert "email" not in response.text.lower()


def test_tc011_sign_in_fails_with_an_unregistered_email(
    client: TestClient, db_session: Session
) -> None:
    pw = strong_password()
    ensure_user(
        db_session,
        email="mina@example.com",
        password=pw,
        role=USER_ROLE,
        username="mina2002",
    )

    wrong_password = client.post(
        "/auth/login",
        json={"email": "mina@example.com", "password": "WrongPass1!"},
    )
    unknown_email = client.post(
        "/auth/login",
        json={"email": "nomember@example.com", "password": pw},
    )

    assert wrong_password.status_code == 401, wrong_password.text
    assert unknown_email.status_code == 401, unknown_email.text
    assert "token" not in unknown_email.json()
    assert unknown_email.json() == wrong_password.json()
    assert "nomember@example.com" not in unknown_email.text


def test_tc014_sign_out_revokes_the_session_so_member_only_calls_fail(
    client: TestClient, db_session: Session
) -> None:
    pw = strong_password()
    ensure_user(
        db_session,
        email="mina@example.com",
        password=pw,
        role=USER_ROLE,
        username="mina2002",
    )

    login = client.post("/auth/login", json={"email": "mina@example.com", "password": pw})
    assert login.status_code == 200, login.text
    tok = login.json()["token"]
    client.headers["Authorization"] = f"Bearer {tok}"

    logout = client.post("/auth/logout")
    assert logout.status_code == 204, logout.text

    me = client.get("/auth/me")
    assert me.status_code == 401, me.text


def test_tc016_session_becomes_invalid_once_idle_beyond_the_configured_expiry(
    client: TestClient, db_session: Session
) -> None:
    pw = strong_password()
    ensure_user(
        db_session,
        email="mina@example.com",
        password=pw,
        role=USER_ROLE,
        username="mina2002",
    )

    login = client.post("/auth/login", json={"email": "mina@example.com", "password": pw})
    assert login.status_code == 200, login.text
    tok = login.json()["token"]
    client.headers["Authorization"] = f"Bearer {tok}"

    fresh = client.get("/auth/me")
    assert fresh.status_code == 200, fresh.text

    # Simulate the member having been idle beyond the configured expiry period by pushing
    # the session's last-active mark back past the app's configured IDLE_TIMEOUT, rather
    # than sleeping in real time (the case's 60s/70s figures are not literal sleeps here).
    session_row = db_session.scalars(
        select(UserSession).where(UserSession.token_hash == _hash_token(tok))
    ).first()
    assert session_row is not None
    session_row.last_active_at = _now() - IDLE_TIMEOUT - timedelta(minutes=1)
    db_session.flush()

    idle = client.get("/auth/me")
    assert idle.status_code == 401, idle.text
