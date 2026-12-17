"""Integration tests for US-004: view a public member profile.

Covers GET /users/{username} and GET /users/{username}/posts returning username,
display name, bio and posts for a member with a public profile (AC-011), including
a member with no posts, a non-existent username, and reaching the same public data
with no authentication token (AC-012).
"""

from uuid import uuid4

from fastapi.testclient import TestClient

from app.main import app
from tests.helpers import strong_password


def _register(client: TestClient, username: str, display_name: str, bio: str) -> dict:
    """Registers a new member with `username` and returns its id and a signed-in client."""
    pw = strong_password()
    email = f"{username}-{uuid4().hex[:8]}@example.com"
    response = client.post(
        "/auth/register",
        json={
            "email": email,
            "username": username,
            "displayName": display_name,
            "bio": bio,
            "password": pw,
        },
    )
    assert response.status_code == 201, response.text
    body = response.json()

    signed_in = TestClient(app)
    signed_in.headers["Authorization"] = f"Bearer {body['token']}"
    return {"id": body["user"]["id"], "username": username, "client": signed_in}


def test_tc001_public_profile_and_posts_returned_for_a_member_with_a_public_profile(
    client: TestClient,
) -> None:
    elena = _register(client, "elena_art", "Elena García", "Oil painter from Madrid")
    post_1 = elena["client"].post("/posts", json={"text": "Sunset over the Prado"})
    assert post_1.status_code == 201, post_1.text
    post_2 = elena["client"].post("/posts", json={"text": "New studio tour"})
    assert post_2.status_code == 201, post_2.text

    profile_response = client.get("/users/elena_art")

    assert profile_response.status_code == 200, profile_response.text
    profile = profile_response.json()
    assert profile["username"] == "elena_art"
    assert profile["displayName"] == "Elena García"
    assert profile["bio"] == "Oil painter from Madrid"

    posts_response = client.get("/users/elena_art/posts", params={"page": 1})

    assert posts_response.status_code == 200, posts_response.text
    post_contents = [p["content"] for p in posts_response.json()["posts"]]
    assert "Sunset over the Prado" in post_contents
    assert "New studio tour" in post_contents


def test_tc002_viewing_a_profile_for_a_username_that_does_not_exist(
    client: TestClient,
) -> None:
    response = client.get("/users/ghostuser404")

    assert response.status_code == 404, response.text


def test_tc004_profile_with_no_posts_shows_an_empty_posts_list(
    client: TestClient,
) -> None:
    _register(client, "noah_quiet", "Noah Clarke", "Just joined, nothing posted yet")

    profile_response = client.get("/users/noah_quiet")

    assert profile_response.status_code == 200, profile_response.text
    profile = profile_response.json()
    assert profile["username"] == "noah_quiet"
    assert profile["displayName"] == "Noah Clarke"
    assert profile["bio"] == "Just joined, nothing posted yet"

    posts_response = client.get("/users/noah_quiet/posts", params={"page": 1})

    assert posts_response.status_code == 200, posts_response.text
    assert posts_response.json()["posts"] == []


def test_tc005_profile_and_posts_reachable_without_a_session_token(
    client: TestClient,
) -> None:
    elena = _register(client, "elena_art", "Elena García", "Oil painter from Madrid")
    post_1 = elena["client"].post("/posts", json={"text": "Sunset over the Prado"})
    assert post_1.status_code == 201, post_1.text
    post_2 = elena["client"].post("/posts", json={"text": "New studio tour"})
    assert post_2.status_code == 201, post_2.text

    assert "Authorization" not in client.headers

    profile_response = client.get("/users/elena_art")

    assert profile_response.status_code == 200, profile_response.text
    profile = profile_response.json()
    assert profile["username"] == "elena_art"
    assert profile["displayName"] == "Elena García"
    assert profile["bio"] == "Oil painter from Madrid"

    posts_response = client.get("/users/elena_art/posts", params={"page": 1})

    assert posts_response.status_code == 200, posts_response.text
    post_contents = [p["content"] for p in posts_response.json()["posts"]]
    assert "Sunset over the Prado" in post_contents
    assert "New studio tour" in post_contents
