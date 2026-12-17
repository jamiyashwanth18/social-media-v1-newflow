"""US-003: delete my own account and data (AC-008, AC-009, AC-010).

DELETE /account permanently deletes the caller's account, profile, posts, replies,
likes and follow relationships (removed or anonymised) and ends their active
sessions (NFR-004, NFR-007), but only when `confirm=true`; otherwise (AC-010) the
account and data remain unchanged.
"""

from uuid import uuid4

from fastapi.testclient import TestClient

from tests.helpers import strong_password


def _register_member(client: TestClient, *, username: str, display_name: str, bio: str) -> dict:
    """Make a member through the public endpoint this contract gives for it."""
    suffix = uuid4().hex[:8]
    response = client.post(
        "/auth/register",
        json={
            "email": f"{username}-{suffix}@example.com",
            "username": username,
            "displayName": display_name,
            "bio": bio,
            "password": strong_password(),
        },
    )
    assert response.status_code == 201, response.text
    body = response.json()
    return {
        "user": body["user"],
        "token": body["token"],
        "email": body["user"]["email"],
    }


def test_tc077_deletion_request_without_being_signed_in_is_rejected(
    client: TestClient,
) -> None:
    assert "Authorization" not in client.headers

    response = client.request("DELETE", "/account", json={"confirm": True})

    assert response.status_code == 401, response.text


def test_tc078_signing_in_with_old_credentials_fails_after_account_deletion(
    client: TestClient,
) -> None:
    pw = strong_password()
    suffix = uuid4().hex[:8]
    email = f"elena.vu-{suffix}@example.com"
    username = f"elena_vu_{suffix}"

    register = client.post(
        "/auth/register",
        json={
            "email": email,
            "username": username,
            "displayName": "Elena Vu",
            "bio": "Loves hiking.",
            "password": pw,
        },
    )
    assert register.status_code == 201, register.text
    tok = register.json()["token"]
    client.headers["Authorization"] = f"Bearer {tok}"

    delete = client.request("DELETE", "/account", json={"confirm": True})
    assert delete.status_code == 204, delete.text

    login = client.post("/auth/login", json={"email": email, "password": pw})

    assert login.status_code == 401, login.text
    assert "token" not in login.json()


def test_tc080_deletion_request_without_confirmation_leaves_account_unchanged(
    client: TestClient,
) -> None:
    suffix = uuid4().hex[:8]
    username = f"liam_cruz_{suffix}"
    member = _register_member(
        client,
        username=username,
        display_name="Liam Cruz",
        bio="Enjoys chess.",
    )
    client.headers["Authorization"] = f"Bearer {member['token']}"

    delete = client.request("DELETE", "/account", json={"confirm": False})
    assert delete.status_code == 400, delete.text

    me = client.get("/auth/me")
    assert me.status_code == 200, me.text
    assert me.json()["email"] == member["email"]

    profile = client.get(f"/users/{username}")
    assert profile.status_code == 200, profile.text
    body = profile.json()
    assert body["displayName"] == "Liam Cruz"
    assert body["bio"] == "Enjoys chess."
