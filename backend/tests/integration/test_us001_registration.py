"""Integration tests for US-001: register with email and password.

Covers POST /auth/register and GET /auth/me: successful registration and sign-in
(AC-001), duplicate email/username rejection (AC-002), and weak password / blank
field rejection (AC-003).
"""

from uuid import uuid4

from fastapi.testclient import TestClient

from tests.helpers import strong_password


def _unique(local_part: str) -> str:
    """A unique email derived from a case's base address, so reruns never collide."""
    name, domain = local_part.split("@", 1)
    return f"{name}+{uuid4().hex[:8]}@{domain}"


def test_tc016_successful_registration_creates_account_and_signs_in(
    client: TestClient,
) -> None:
    email = _unique("liam.nguyen@example.com")
    username = f"liam_nguyen_{uuid4().hex[:8]}"
    pw = strong_password()
    payload = {
        "email": email,
        "username": username,
        "displayName": "Liam Nguyen",
        "bio": "Exploring the world one post at a time.",
        "password": pw,
    }

    response = client.post("/auth/register", json=payload)

    assert response.status_code == 201, response.text
    assert pw not in response.text
    body = response.json()
    assert body["token"]
    assert body["user"]["username"] == username

    token = body["token"]
    client.headers["Authorization"] = f"Bearer {token}"
    me_response = client.get("/auth/me")

    assert me_response.status_code == 200, me_response.text
    assert pw not in me_response.text
    assert me_response.json()["username"] == username


def test_tc018_registration_rejected_when_email_or_username_already_in_use(
    client: TestClient,
) -> None:
    pw = strong_password()
    email = _unique("nora.patel@example.com")
    username = f"nora_patel_{uuid4().hex[:8]}"
    original = {
        "email": email,
        "username": username,
        "displayName": "Nora Patel",
        "bio": "Original member bio",
        "password": pw,
    }
    seeded = client.post("/auth/register", json=original)
    assert seeded.status_code == 201, seeded.text

    reused_email = client.post(
        "/auth/register",
        json={
            "email": email,
            "username": f"nora_patel2_{uuid4().hex[:8]}",
            "displayName": "Members Two",
            "bio": "New member bio",
            "password": pw,
        },
    )

    assert reused_email.status_code == 409, reused_email.text
    assert "already" in reused_email.text.lower() or "use" in reused_email.text.lower()

    reused_username = client.post(
        "/auth/register",
        json={
            "email": _unique("new.visitor@example.com"),
            "username": username,
            "displayName": "New Visitor",
            "bio": "Hello there",
            "password": pw,
        },
    )

    assert reused_username.status_code == 409, reused_username.text
    assert "already" in reused_username.text.lower() or "use" in reused_username.text.lower()

    # Only the original account exists: it can still sign in with its own password.
    login_check = client.post("/auth/login", json={"email": email, "password": pw})
    assert login_check.status_code == 200, login_check.text


def test_tc020_registration_rejected_for_weak_password(client: TestClient) -> None:
    email = _unique("priya.rao@example.com")
    weak_value = "1234"
    username = f"priya_rao_{uuid4().hex[:8]}"
    payload = {
        "email": email,
        "username": username,
        "displayName": "Priya Rao",
        "bio": "New here!",
        "password": weak_value,
    }

    response = client.post("/auth/register", json=payload)

    assert response.status_code == 422, response.text
    assert "password" in response.text.lower()

    login_check = client.post("/auth/login", json={"email": email, "password": weak_value})
    assert login_check.status_code in (401, 422)


def test_tc021_registration_rejected_when_username_is_blank(client: TestClient) -> None:
    email = _unique("oscar.diaz@example.com")
    pw = strong_password()
    payload = {
        "email": email,
        "username": "",
        "displayName": "Oscar Diaz",
        "bio": "Hi there",
        "password": pw,
    }

    response = client.post("/auth/register", json=payload)

    assert response.status_code == 422, response.text
    assert "username" in response.text.lower()

    login_check = client.post("/auth/login", json={"email": email, "password": pw})
    assert login_check.status_code == 401, login_check.text
