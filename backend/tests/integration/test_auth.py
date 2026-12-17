"""Sign-in, proved on the test database. Part of the scaffold's test kit.

The `auth_client` fixture (tests/conftest.py) signs in the same way, so a failure here
explains a failure in every test that uses it.
"""

import datetime as datetime_module
import secrets
import time
from datetime import datetime, timedelta
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.auth import USER_ROLE, ensure_user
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


# US-001: register with email and password (AC-001, AC-002, AC-003).


def test_tc006_register_with_valid_unique_data_creates_account_and_signs_in(
    client: TestClient,
) -> None:
    suffix = uuid4().hex[:8]
    email = f"alice.nguyen-{suffix}@example.com"
    username = f"alice_n_{suffix}"
    pw = strong_password()

    response = client.post(
        "/auth/register",
        json={
            "email": email,
            "username": username,
            "displayName": "Alice Nguyen",
            "bio": "Love hiking and coffee.",
            "password": pw,
        },
    )

    assert response.status_code == 201, response.text
    body = response.json()
    assert "user" in body
    assert "token" in body
    raw = response.text
    assert pw not in raw
    assert "password" not in body["user"]
    assert "passwordHash" not in body["user"]

    tok = body["token"]
    client.headers["Authorization"] = f"Bearer {tok}"
    me = client.get("/auth/me")

    assert me.status_code == 200, me.text
    me_body = me.json()
    assert me_body["email"] == email
    assert me_body["username"] == username


def test_tc008_register_rejected_when_email_already_registered(client: TestClient) -> None:
    suffix = uuid4().hex[:8]
    email = f"carlos.diaz-{suffix}@example.com"

    first = client.post(
        "/auth/register",
        json={
            "email": email,
            "username": f"carlos_d_{suffix}",
            "displayName": "Carlos Diaz",
            "bio": "Runner",
            "password": strong_password(),
        },
    )
    assert first.status_code == 201, first.text

    second = client.post(
        "/auth/register",
        json={
            "email": email,
            "username": f"carlos_d2_{suffix}",
            "displayName": "Carlos D",
            "bio": "New bio",
            "password": strong_password(),
        },
    )

    assert second.status_code == 409, second.text


def test_tc009_register_rejected_when_username_already_registered(client: TestClient) -> None:
    suffix = uuid4().hex[:8]
    username = f"priya_m_{suffix}"

    first = client.post(
        "/auth/register",
        json={
            "email": f"priya.mehta-{suffix}@example.com",
            "username": username,
            "displayName": "Priya Mehta",
            "bio": "Photographer",
            "password": strong_password(),
        },
    )
    assert first.status_code == 201, first.text

    second = client.post(
        "/auth/register",
        json={
            "email": f"priya.alt-{suffix}@example.com",
            "username": username,
            "displayName": "Priya A",
            "bio": "Alt bio",
            "password": strong_password(),
        },
    )

    assert second.status_code == 409, second.text


def test_tc011_register_rejected_for_password_below_minimum_strength(
    client: TestClient,
) -> None:
    suffix = uuid4().hex[:8]

    response = client.post(
        "/auth/register",
        json={
            "email": f"lena.park-{suffix}@example.com",
            "username": f"lena_p_{suffix}",
            "displayName": "Lena Park",
            "bio": "Artist",
            "password": "12345",
        },
    )

    assert response.status_code == 422, response.text
    body = response.json()
    detail = body["detail"]
    if isinstance(detail, list):
        fields = {str(item["loc"][-1]) for item in detail}
        assert "password" in fields
    else:
        assert "password" in str(detail).lower()


def test_tc012_register_rejected_when_required_field_is_blank(client: TestClient) -> None:
    suffix = uuid4().hex[:8]

    response = client.post(
        "/auth/register",
        json={
            "email": f"omar.said-{suffix}@example.com",
            "username": f"omar_s_{suffix}",
            "displayName": "",
            "bio": "Writer",
            "password": strong_password(),
        },
    )

    assert response.status_code == 422, response.text
    body = response.json()
    fields = {str(item["loc"][-1]) for item in body["detail"]}
    assert "displayName" in fields


# US-002: sign in and sign out (AC-004, AC-005, AC-006, AC-007).


def _registered_member(db_session: Session) -> tuple[str, str]:
    """A fresh, verified member (diego01-like) this test owns alone."""
    email = f"diego-{uuid4().hex[:8]}@example.com"
    pw = strong_password()
    ensure_user(db_session, email=email, password=pw, role=USER_ROLE)
    return email, pw


def test_tc015_sign_in_with_correct_credentials_returns_user_and_token(
    client: TestClient, db_session: Session
) -> None:
    email, pw = _registered_member(db_session)

    response = client.post("/auth/login", json={"email": email, "password": pw})

    assert response.status_code == 200, response.text
    body = response.json()
    tok = body["token"]
    assert tok

    client.headers["Authorization"] = f"Bearer {tok}"
    me = client.get("/auth/me")

    assert me.status_code == 200, me.text
    assert me.json()["email"] == email


def test_tc017_sign_in_fails_with_same_generic_message_for_wrong_password_or_email(
    client: TestClient, db_session: Session
) -> None:
    email, pw = _registered_member(db_session)

    wrong_password_attempt = client.post(
        "/auth/login", json={"email": email, "password": pw + "-x9"}
    )
    unknown_email_attempt = client.post(
        "/auth/login",
        json={"email": f"unknown-{uuid4().hex[:8]}@example.com", "password": pw},
    )

    assert wrong_password_attempt.status_code == 401, wrong_password_attempt.text
    assert unknown_email_attempt.status_code == 401, unknown_email_attempt.text
    assert "token" not in wrong_password_attempt.json()
    assert "token" not in unknown_email_attempt.json()
    assert wrong_password_attempt.json()["detail"] == unknown_email_attempt.json()["detail"]


def test_tc019_sign_out_revokes_the_session_token(client: TestClient, db_session: Session) -> None:
    email, pw = _registered_member(db_session)

    login = client.post("/auth/login", json={"email": email, "password": pw})
    assert login.status_code == 200, login.text
    tok = login.json()["token"]
    client.headers["Authorization"] = f"Bearer {tok}"

    me_before = client.get("/auth/me")
    assert me_before.status_code == 200, me_before.text
    assert me_before.json()["email"] == email

    logout = client.post("/auth/logout")
    assert logout.status_code == 204, logout.text

    me_after = client.get("/auth/me")
    assert me_after.status_code == 401, me_after.text


def test_tc021_idle_session_beyond_expiry_becomes_invalid(
    client: TestClient, db_session: Session, monkeypatch: pytest.MonkeyPatch
) -> None:
    email, pw = _registered_member(db_session)

    login = client.post("/auth/login", json={"email": email, "password": pw})
    assert login.status_code == 200, login.text
    tok = login.json()["token"]
    client.headers["Authorization"] = f"Bearer {tok}"

    # Simulate the clock advancing well beyond any configured idle-expiry period
    # (no test kit hook names the configured value, so this jumps far enough ahead
    # that it is beyond it whatever it is set to).
    future = datetime.now(datetime_module.UTC) + timedelta(days=3650)

    class _FrozenDateTime(datetime_module.datetime):
        @classmethod
        def now(cls, tz=None):  # type: ignore[override]
            return future if tz is not None else future.replace(tzinfo=None)

        @classmethod
        def utcnow(cls):  # type: ignore[override]
            return future.replace(tzinfo=None)

    monkeypatch.setattr(datetime_module, "datetime", _FrozenDateTime)
    monkeypatch.setattr(time, "time", lambda: future.timestamp())

    response = client.get("/auth/me")

    assert response.status_code == 401, response.text
