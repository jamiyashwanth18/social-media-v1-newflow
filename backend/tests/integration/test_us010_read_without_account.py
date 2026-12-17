"""US-010: read posts without an account (AC-024, AC-025).

A logged-out visitor can read a post, a post's replies, a public profile and the
explore timeline without signing in. The same visitor is rejected with the
not-signed-in status when trying to like, reply, follow or report. Each test
registers its own members through `/auth/register` and makes its own posts and
replies through the API, then drops the Authorization header before the call
under test.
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


def _auth(token: str) -> dict:
    return {"Authorization": f"Bearer {token}"}


def _create_post(client: TestClient, *, token: str, text: str) -> dict:
    response = client.post("/posts", json={"text": text}, headers=_auth(token))
    assert response.status_code == 201, response.text
    return response.json()


def _register_maria(client: TestClient) -> dict:
    """Registers maria_dev with the cases' bio, returning the register response."""
    suffix = uuid4().hex[:8]
    return _register(
        client,
        email=f"maria-{suffix}@example.com",
        username="maria_dev",
        display_name="Maria Dev",
        bio="Backend engineer and coffee enthusiast, building APIs by day.",
        password=strong_password(),
    )


def test_tc123_read_a_single_post_without_signing_in(client: TestClient) -> None:
    maria = _register_maria(client)
    post = _create_post(client, token=maria["token"], text="Hello world, excited to join!")
    post_id = post["id"]

    assert "Authorization" not in client.headers
    response = client.get(f"/posts/{post_id}")

    assert response.status_code == 200, response.text
    body = response.json()
    assert body["text"] == "Hello world, excited to join!"
    assert "likeCount" in body
    assert body["likedByViewer"] is False


def test_tc124_read_a_posts_replies_without_signing_in(client: TestClient) -> None:
    maria = _register_maria(client)
    post = _create_post(client, token=maria["token"], text="Hello world, excited to join!")
    post_id = post["id"]
    reply = client.post(
        f"/posts/{post_id}/replies",
        json={"text": "Interesting read!"},
        headers=_auth(maria["token"]),
    )
    assert reply.status_code == 201, reply.text

    assert "Authorization" not in client.headers
    response = client.get(f"/posts/{post_id}/replies", params={"page": 1})

    assert response.status_code == 200, response.text
    items = response.json()["items"]
    match = next((item for item in items if item["id"] == reply.json()["id"]), None)
    assert match is not None, items
    assert match["text"] == "Interesting read!"


def test_tc125_read_a_public_profile_without_signing_in(client: TestClient) -> None:
    _register_maria(client)

    assert "Authorization" not in client.headers
    response = client.get("/users/maria_dev")

    assert response.status_code == 200, response.text
    body = response.json()
    assert body["username"] == "maria_dev"
    assert body["displayName"] == "Maria Dev"
    assert body["bio"] == "Backend engineer and coffee enthusiast, building APIs by day."
    assert "followersCount" in body
    assert "followingCount" in body


def test_tc126_read_the_explore_timeline_without_signing_in(client: TestClient) -> None:
    maria = _register_maria(client)
    post_301 = _create_post(client, token=maria["token"], text="Hello world, excited to join!")
    post_302 = _create_post(client, token=maria["token"], text="Just shipped a new feature.")

    assert "Authorization" not in client.headers
    response = client.get("/feed/explore", params={"page": 1})

    assert response.status_code == 200, response.text
    ids = [item["id"] for item in response.json()["items"]]
    assert post_301["id"] in ids
    assert post_302["id"] in ids
    assert ids.index(post_302["id"]) < ids.index(post_301["id"])


def test_tc130_liking_a_post_is_rejected_for_a_logged_out_caller(client: TestClient) -> None:
    maria = _register_maria(client)
    post = _create_post(client, token=maria["token"], text="Hello world, excited to join!")
    post_id = post["id"]

    assert "Authorization" not in client.headers
    response = client.post(f"/posts/{post_id}/like")

    assert response.status_code == 401, response.text

    fetched = client.get(f"/posts/{post_id}")
    assert fetched.status_code == 200, fetched.text
    assert fetched.json()["likeCount"] == 0


def test_tc131_replying_to_a_post_is_rejected_for_a_logged_out_caller(
    client: TestClient,
) -> None:
    maria = _register_maria(client)
    post = _create_post(client, token=maria["token"], text="Hello world, excited to join!")
    post_id = post["id"]

    assert "Authorization" not in client.headers
    response = client.post(
        f"/posts/{post_id}/replies",
        json={"text": "Trying to reply without signing in"},
    )

    assert response.status_code == 401, response.text

    replies = client.get(f"/posts/{post_id}/replies", params={"page": 1})
    assert replies.status_code == 200, replies.text
    assert replies.json()["items"] == []


def test_tc132_following_a_member_is_rejected_for_a_logged_out_caller(
    client: TestClient,
) -> None:
    maria = _register_maria(client)
    maria_id = maria["user"]["id"]

    assert "Authorization" not in client.headers
    response = client.post(f"/users/{maria_id}/follow")

    assert response.status_code == 401, response.text

    profile = client.get("/users/maria_dev")
    assert profile.status_code == 200, profile.text
    assert profile.json()["followersCount"] == 0


def test_tc133_reporting_a_post_is_rejected_for_a_logged_out_caller(
    client: TestClient,
) -> None:
    maria = _register_maria(client)
    post = _create_post(client, token=maria["token"], text="Hello world, excited to join!")
    post_id = post["id"]

    assert "Authorization" not in client.headers
    response = client.post(f"/posts/{post_id}/report", json={})

    assert response.status_code == 401, response.text
