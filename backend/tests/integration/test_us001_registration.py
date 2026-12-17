"""Integration tests for US-001: register with email and password.

Covers POST /auth/register and GET /auth/me: successful registration (AC-001),
duplicate email/username rejection (AC-002), and weak password/blank field
rejection (AC-003).
"""

from fastapi.testclient import TestClient


def test_tc018_successful_registration_creates_account_and_signs_in(
    client: TestClient,
) -> None:
    password = "Str0ngP@ss2026"
    payload = {
        "email": "emma.new01@example.com",
        "username": "emma_new01",
        "displayName": "Emma New",
        "bio": "Hiking and coffee enthusiast.",
        "password": password,
    }

    response = client.post("/auth/register", json=payload)

    assert response.status_code == 201, response.text
    assert password not in response.text
    body = response.json()
    assert body["token"]
    assert body["user"]["username"] == "emma_new01"
    assert body["user"]["displayName"] == "Emma New"

    token = body["token"]
    client.headers["Authorization"] = f"Bearer {token}"
    me_response = client.get("/auth/me")

    assert me_response.status_code == 200, me_response.text
    assert password not in me_response.text
    me_body = me_response.json()
    assert me_body["username"] == "emma_new01"
    assert "password" not in me_body


def test_tc020_registration_rejected_when_email_already_registered(
    client: TestClient,
) -> None:
    password = "Str0ngP@ss2026"
    original = {
        "email": "olivia.existing@example.com",
        "username": "olivia_existing",
        "displayName": "Olivia Existing",
        "bio": "Already a member.",
        "password": password,
    }
    first = client.post("/auth/register", json=original)
    assert first.status_code == 201, first.text

    duplicate = {
        "email": "olivia.existing@example.com",
        "username": "olivia_second",
        "displayName": "Olivia Second",
        "bio": "Trying to sign up twice.",
        "password": password,
    }

    response = client.post("/auth/register", json=duplicate)

    assert response.status_code == 409, response.text
    assert "email" in response.text.lower()
    assert "already" in response.text.lower() or "use" in response.text.lower()


def test_tc021_registration_rejected_when_username_already_registered(
    client: TestClient,
) -> None:
    password = "Str0ngP@ss2026"
    original = {
        "email": "olivia.existing@example.com",
        "username": "olivia_existing",
        "displayName": "Olivia Existing",
        "bio": "Already a member.",
        "password": password,
    }
    first = client.post("/auth/register", json=original)
    assert first.status_code == 201, first.text

    duplicate = {
        "email": "olivia.third@example.com",
        "username": "olivia_existing",
        "displayName": "Olivia Third",
        "bio": "Another attempt.",
        "password": password,
    }

    response = client.post("/auth/register", json=duplicate)

    assert response.status_code == 409, response.text
    assert "username" in response.text.lower()
    assert "already" in response.text.lower() or "use" in response.text.lower()


def test_tc023_registration_rejected_when_password_too_weak(client: TestClient) -> None:
    payload = {
        "email": "noah.weak03@example.com",
        "username": "noah_weak03",
        "displayName": "Noah Weak",
        "bio": "Testing a weak password.",
        "password": "12345",
    }

    response = client.post("/auth/register", json=payload)

    assert response.status_code == 422, response.text
    assert "password" in response.text.lower()

    login_check = client.post(
        "/auth/login",
        json={"email": "noah.weak03@example.com", "password": "12345"},
    )
    assert login_check.status_code in (401, 422)


def test_tc024_registration_rejected_when_required_field_is_blank(client: TestClient) -> None:
    payload = {
        "email": "mia.blank04@example.com",
        "username": "mia_blank04",
        "displayName": "",
        "bio": "Testing a blank field.",
        "password": "Str0ngP@ss2026",
    }

    response = client.post("/auth/register", json=payload)

    assert response.status_code == 422, response.text
    assert (
        "displayname" in response.text.lower().replace(" ", "").replace("_", "")
        or "display name" in response.text.lower()
    )

    login_check = client.post(
        "/auth/login",
        json={"email": "mia.blank04@example.com", "password": "Str0ngP@ss2026"},
    )
    assert login_check.status_code == 401
