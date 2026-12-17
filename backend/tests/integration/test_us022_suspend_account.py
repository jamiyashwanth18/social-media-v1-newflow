"""US-022: suspend a member's account (AC-050, AC-051).

Each test registers its own members through `/auth/register`, signs in through
`/auth/login`, and exercises `POST /moderation/users/{id}/suspend` with the
`admin_client`/`auth_client` fixtures (an admin/moderator and a regular member,
signed in by the kit) alongside the plain `client` fixture, which shares the
same database transaction within one test.
"""

from uuid import uuid4

from fastapi.testclient import TestClient

from tests.helpers import strong_password


def _register(
    client: TestClient, *, email: str, username: str, display_name: str, bio: str, password: str
) -> dict:
    """Registers a member through the public endpoint this contract gives for it."""
    response = client.post(
        "/auth/register",
        json={
            "email": email,
            "username": username,
            "displayName": display_name,
            "bio": bio,
            "password": password,
        },
    )
    assert response.status_code == 201, response.text
    return response.json()


def _login(client: TestClient, *, email: str, password: str) -> str:
    response = client.post("/auth/login", json={"email": email, "password": password})
    assert response.status_code == 200, response.text
    return response.json()["token"]


def _auth(token: str) -> dict:
    return {"Authorization": f"Bearer {token}"}


def test_tc155_suspending_an_account_ends_its_session_and_blocks_posting(
    client: TestClient, admin_client: TestClient
) -> None:
    lucas_pw = strong_password()
    lucas = _register(
        client,
        email=f"lucas.ray-{uuid4().hex[:8]}@example.com",
        username=f"lucas_ray_{uuid4().hex[:8]}",
        display_name="Lucas Ray",
        bio="Shares updates.",
        password=lucas_pw,
    )
    lucas_id = lucas["user"]["id"]
    lucas_tok = lucas["token"]

    suspend = admin_client.post(f"/moderation/users/{lucas_id}/suspend", json={})
    assert suspend.status_code == 200, suspend.text
    assert suspend.json()["isSuspended"] is True

    me = client.get("/auth/me", headers=_auth(lucas_tok))
    assert me.status_code == 401, me.text

    post = client.post(
        "/posts",
        json={"text": "Trying to post after suspension"},
        headers=_auth(lucas_tok),
    )
    assert post.status_code == 401, post.text


def test_tc156_regular_member_cannot_suspend_an_account(
    client: TestClient, auth_client: TestClient
) -> None:
    maria_pw = strong_password()
    maria = _register(
        client,
        email=f"maria.dev-{uuid4().hex[:8]}@example.com",
        username=f"maria_dev_{uuid4().hex[:8]}",
        display_name="Maria Dev",
        bio="Backend engineer and coffee enthusiast.",
        password=maria_pw,
    )
    maria_id = maria["user"]["id"]

    response = auth_client.post(f"/moderation/users/{maria_id}/suspend", json={})
    assert response.status_code == 403, response.text

    profile = client.get(f"/users/{maria['user']['username']}")
    assert profile.status_code == 200, profile.text


def test_tc157_lifting_a_suspension_restores_sign_in_ability(
    client: TestClient, admin_client: TestClient
) -> None:
    lucas_pw = strong_password()
    lucas_email = f"lucas.ray-{uuid4().hex[:8]}@example.com"
    lucas = _register(
        client,
        email=lucas_email,
        username=f"lucas_ray_{uuid4().hex[:8]}",
        display_name="Lucas Ray",
        bio="Shares updates.",
        password=lucas_pw,
    )
    lucas_id = lucas["user"]["id"]

    suspend = admin_client.post(f"/moderation/users/{lucas_id}/suspend", json={})
    assert suspend.status_code == 200, suspend.text

    lift = admin_client.post(f"/moderation/users/{lucas_id}/suspend", json={"lift": True})
    assert lift.status_code == 200, lift.text
    assert lift.json()["isSuspended"] is False

    login = client.post("/auth/login", json={"email": lucas_email, "password": lucas_pw})
    assert login.status_code == 200, login.text
    assert "token" in login.json()


def test_tc159_suspending_a_non_existent_account_is_refused(admin_client: TestClient) -> None:
    response = admin_client.post("/moderation/users/user-999999/suspend", json={})
    assert response.status_code == 404, response.text


def test_tc160_suspended_member_refused_on_sign_in_attempt(
    client: TestClient, admin_client: TestClient
) -> None:
    lucas_pw = strong_password()
    lucas_email = f"lucas.ray-{uuid4().hex[:8]}@example.com"
    lucas = _register(
        client,
        email=lucas_email,
        username=f"lucas_ray_{uuid4().hex[:8]}",
        display_name="Lucas Ray",
        bio="Shares updates.",
        password=lucas_pw,
    )
    lucas_id = lucas["user"]["id"]

    suspend = admin_client.post(f"/moderation/users/{lucas_id}/suspend", json={})
    assert suspend.status_code == 200, suspend.text

    login = client.post("/auth/login", json={"email": lucas_email, "password": lucas_pw})
    assert login.status_code == 403, login.text
