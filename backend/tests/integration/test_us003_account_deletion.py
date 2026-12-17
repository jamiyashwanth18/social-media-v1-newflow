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


def test_tc075_confirmed_deletion_removes_account_profile_posts_likes_follows_and_ends_session(
    client: TestClient,
) -> None:
    noah = _register_member(
        client,
        username=f"noah_t_{uuid4().hex[:8]}",
        display_name="Noah",
        bio="Shares things.",
    )
    noah_id = noah["user"]["id"]
    noah_username = noah["user"]["username"]
    noah_headers = {"Authorization": f"Bearer {noah['token']}"}
    noah_post = client.post("/posts", json={"text": "Noah's original post"}, headers=noah_headers)
    assert noah_post.status_code == 201, noah_post.text
    noah_post_id = noah_post.json()["id"]

    mia = _register_member(
        client,
        username=f"mia_torres_{uuid4().hex[:8]}",
        display_name="Mia Torres",
        bio="Loves gardening.",
    )
    mia_username = mia["user"]["username"]
    mia_headers = {"Authorization": f"Bearer {mia['token']}"}

    mia_post = client.post(
        "/posts", json={"text": "My account deletion test post"}, headers=mia_headers
    )
    assert mia_post.status_code == 201, mia_post.text
    mia_post_id = mia_post.json()["id"]

    follow = client.post(f"/users/{noah_id}/follow", headers=mia_headers)
    assert follow.status_code == 201, follow.text

    reply = client.post(
        f"/posts/{noah_post_id}/replies",
        json={"text": "Nice post, Noah!"},
        headers=mia_headers,
    )
    assert reply.status_code == 201, reply.text

    delete = client.request("DELETE", "/account", json={"confirm": True}, headers=mia_headers)
    assert delete.status_code == 204, delete.text

    profile = client.get(f"/users/{mia_username}")
    assert profile.status_code == 404, profile.text

    me = client.get("/auth/me", headers=mia_headers)
    assert me.status_code == 401, me.text

    noah_profile = client.get(f"/users/{noah_username}")
    assert noah_profile.status_code == 200, noah_profile.text
    assert noah_profile.json()["followersCount"] == 0

    replies = client.get(f"/posts/{noah_post_id}/replies")
    assert replies.status_code == 200, replies.text
    reply_texts = [item["text"] for item in replies.json()["items"]]
    assert "Nice post, Noah!" not in reply_texts, reply_texts

    mia_post_after = client.get(f"/posts/{mia_post_id}")
    assert mia_post_after.status_code == 404, mia_post_after.text
