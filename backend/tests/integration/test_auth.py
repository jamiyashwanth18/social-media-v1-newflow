"""Sign-in, proved on the test database. Part of the scaffold's test kit.

The `auth_client` fixture (tests/conftest.py) signs in the same way, so a failure here
explains a failure in every test that uses it.
"""

import secrets
from uuid import uuid4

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
