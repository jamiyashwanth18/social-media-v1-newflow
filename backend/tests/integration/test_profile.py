"""Integration tests for US-004 and US-006: view and edit a public member profile.

US-004: GET /users/{username} and GET /users/{username}/posts show the public profile
and post list to a signed-in member and to a logged-out visitor alike (AC-011, AC-012).

US-006: PATCH /account/profile lets a signed-in member update their own display name and
bio, which then shows on their public profile (AC-015), and rejects a bio over the
allowed length (AC-016).
"""

from uuid import uuid4

from fastapi.testclient import TestClient

from app.main import app
from tests.helpers import strong_password


def _register_carol(client: TestClient) -> TestClient:
    """Registers member carol (username carol) and returns a client signed in as her."""
    pw = strong_password()
    email = f"carol-{uuid4().hex[:8]}@example.com"
    response = client.post(
        "/auth/register",
        json={
            "email": email,
            "username": "carol",
            "displayName": "Carol Diaz",
            "bio": "Loves hiking and photography",
            "password": pw,
        },
    )
    assert response.status_code == 201, response.text
    body = response.json()

    signed_in = TestClient(app)
    signed_in.headers["Authorization"] = f"Bearer {body['token']}"
    return signed_in


def _register_diana(client: TestClient) -> TestClient:
    """Registers member Diana (username diana99) and returns a client signed in as her."""
    pw = strong_password()
    email = f"diana99-{uuid4().hex[:8]}@example.com"
    response = client.post(
        "/auth/register",
        json={
            "email": email,
            "username": "diana99",
            "displayName": "Diana P.",
            "bio": "Loves hiking",
            "password": pw,
        },
    )
    assert response.status_code == 201, response.text
    body = response.json()

    signed_in = TestClient(app)
    signed_in.headers["Authorization"] = f"Bearer {body['token']}"
    return signed_in


def test_tc001_get_public_profile_fields_for_an_existing_member(client: TestClient) -> None:
    _register_carol(client)

    response = client.get("/users/carol")

    assert response.status_code == 200, response.text
    profile = response.json()
    assert profile["username"] == "carol"
    assert profile["displayName"] == "Carol Diaz"
    assert profile["bio"] == "Loves hiking and photography"


def test_tc002_get_a_members_post_list(client: TestClient) -> None:
    carol = _register_carol(client)
    first_post = carol.post("/posts", json={"text": "Hello world!"})
    assert first_post.status_code == 201, first_post.text
    second_post = carol.post("/posts", json={"text": "Second post about travel"})
    assert second_post.status_code == 201, second_post.text

    response = client.get("/users/carol/posts", params={"page": 1})

    assert response.status_code == 200, response.text
    body = response.json()
    contents = {post["content"] for post in body["posts"]}
    assert contents == {"Hello world!", "Second post about travel"}


def test_tc004_get_profile_for_a_username_that_does_not_exist(client: TestClient) -> None:
    response = client.get("/users/ghost-user-99")

    assert response.status_code == 404, response.text


def test_tc005_get_a_members_profile_with_no_sign_in(client: TestClient) -> None:
    _register_carol(client)
    assert "Authorization" not in client.headers

    response = client.get("/users/carol")

    assert response.status_code == 200, response.text
    profile = response.json()
    assert profile["username"] == "carol"
    assert profile["displayName"] == "Carol Diaz"
    assert profile["bio"] == "Loves hiking and photography"


def test_tc006_get_a_members_posts_with_no_sign_in(client: TestClient) -> None:
    carol = _register_carol(client)
    first_post = carol.post("/posts", json={"text": "Hello world!"})
    assert first_post.status_code == 201, first_post.text
    second_post = carol.post("/posts", json={"text": "Second post about travel"})
    assert second_post.status_code == 201, second_post.text
    assert "Authorization" not in client.headers

    response = client.get("/users/carol/posts", params={"page": 1})

    assert response.status_code == 200, response.text
    body = response.json()
    contents = {post["content"] for post in body["posts"]}
    assert contents == {"Hello world!", "Second post about travel"}


def test_tc029_update_display_name_and_bio_succeeds_and_is_publicly_visible(
    client: TestClient,
) -> None:
    diana = _register_diana(client)

    update_response = diana.patch(
        "/account/profile",
        json={"displayName": "Diana Prince", "bio": "Writer and traveller based in Austin"},
    )

    assert update_response.status_code == 200, update_response.text
    updated = update_response.json()
    assert updated["displayName"] == "Diana Prince"
    assert updated["bio"] == "Writer and traveller based in Austin"

    profile_response = client.get("/users/diana99")

    assert profile_response.status_code == 200, profile_response.text
    profile = profile_response.json()
    assert profile["displayName"] == "Diana Prince"
    assert profile["bio"] == "Writer and traveller based in Austin"


def test_tc030_profile_update_is_rejected_when_not_signed_in(client: TestClient) -> None:
    _register_diana(client)
    assert "Authorization" not in client.headers

    update_response = client.patch(
        "/account/profile",
        json={"displayName": "New Name", "bio": "New bio text"},
    )

    assert update_response.status_code == 401, update_response.text

    profile_response = client.get("/users/diana99")

    assert profile_response.status_code == 200, profile_response.text
    profile = profile_response.json()
    assert profile["displayName"] == "Diana P."
    assert profile["bio"] == "Loves hiking"


def test_tc032_bio_longer_than_the_allowed_length_is_rejected(client: TestClient) -> None:
    diana = _register_diana(client)
    first_update = diana.patch(
        "/account/profile",
        json={"displayName": "Diana P.", "bio": "Writer and traveller based in Austin"},
    )
    assert first_update.status_code == 200, first_update.text

    too_long_bio = "a" * 501
    update_response = diana.patch(
        "/account/profile",
        json={"displayName": "Diana P.", "bio": too_long_bio},
    )

    assert update_response.status_code == 422, update_response.text
    detail = update_response.json()["detail"]
    assert any("bio" in error.get("loc", []) for error in detail)

    profile_response = client.get("/users/diana99")

    assert profile_response.status_code == 200, profile_response.text
    profile = profile_response.json()
    assert profile["bio"] == "Writer and traveller based in Austin"
