"""US-021: remove a reported post (AC-049).

Each test registers its own members through `/auth/register`, signs in through
`/auth/login`, publishes and reports posts through the Post API, and exercises
`POST /moderation/posts/{id}/remove` with the `admin_client` fixture (an
admin/moderator signed in by the kit) and the plain `client` fixture, which
shares the same database transaction within one test.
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


def _create_post(client: TestClient, *, token: str, text: str) -> dict:
    response = client.post("/posts", json={"text": text}, headers=_auth(token))
    assert response.status_code == 201, response.text
    return response.json()


def _follow(client: TestClient, *, token: str, target_id: str) -> None:
    response = client.post(f"/users/{target_id}/follow", headers=_auth(token))
    assert response.status_code == 201, response.text


def _report(client: TestClient, *, token: str, post_id: str, reason: str) -> None:
    response = client.post(
        f"/posts/{post_id}/report", json={"reason": reason}, headers=_auth(token)
    )
    assert response.status_code == 201, response.text


def test_tc138_moderator_removes_a_reported_post(
    client: TestClient, admin_client: TestClient
) -> None:
    maria_pw = strong_password()
    maria = _register(
        client,
        email="maria.dev@example.com",
        username="maria_dev",
        display_name="Maria Dev",
        bio="Backend engineer and coffee enthusiast.",
        password=maria_pw,
    )
    maria_id = maria["user"]["id"]
    maria_tok = maria["token"]

    diego_pw = strong_password()
    diego = _register(
        client,
        email="diego01@example.com",
        username="diego01",
        display_name="Diego",
        bio="Reader and distributed systems enthusiast.",
        password=diego_pw,
    )
    diego_tok = diego["token"]

    jon_pw = strong_password()
    jon = _register(
        client,
        email="jon_wu@example.com",
        username="jon_wu",
        display_name="Jon Wu",
        bio="Member of the community.",
        password=jon_pw,
    )
    jon_tok = jon["token"]

    _follow(client, token=jon_tok, target_id=maria_id)

    post = _create_post(client, token=maria_tok, text="Hello world, excited to join!")
    post_id = post["id"]

    _report(client, token=diego_tok, post_id=post_id, reason="Contains spam links")

    removed = admin_client.post(f"/moderation/posts/{post_id}/remove")
    assert removed.status_code == 200, removed.text
    body = removed.json()
    assert body["postId"] == post_id
    assert body["reportResolved"] is True

    detail = client.get(f"/posts/{post_id}")
    assert detail.status_code == 404, detail.text

    profile_posts = client.get("/users/maria_dev/posts", params={"page": 1})
    assert profile_posts.status_code == 200, profile_posts.text
    assert post_id not in {item["id"] for item in profile_posts.json()["items"]}

    home_feed = client.get("/feed/home", params={"page": 1}, headers=_auth(jon_tok))
    assert home_feed.status_code == 200, home_feed.text
    assert post_id not in {item["id"] for item in home_feed.json()["items"]}

    explore = client.get("/feed/explore", params={"page": 1})
    assert explore.status_code == 200, explore.text
    assert post_id not in {item["id"] for item in explore.json()["items"]}

    reports = admin_client.get("/moderation/reports", params={"page": 1})
    assert reports.status_code == 200, reports.text
    matching = [item for item in reports.json()["items"] if item["postId"] == post_id]
    assert len(matching) == 1
    assert matching[0]["isResolved"] is True


def test_tc139_regular_member_cannot_remove_a_reported_post(
    client: TestClient, auth_client: TestClient
) -> None:
    maria_pw = strong_password()
    maria = _register(
        client,
        email=f"maria-{uuid4().hex[:8]}@example.com",
        username="maria_dev",
        display_name="Maria Dev",
        bio="Backend engineer and coffee enthusiast.",
        password=maria_pw,
    )
    maria_tok = maria["token"]

    post = _create_post(client, token=maria_tok, text="Hello world, excited to join!")
    post_id = post["id"]

    diego_pw = strong_password()
    diego = _register(
        client,
        email=f"diego-{uuid4().hex[:8]}@example.com",
        username="diego01",
        display_name="Diego",
        bio="Reader and distributed systems enthusiast.",
        password=diego_pw,
    )
    diego_tok = diego["token"]

    _report(client, token=diego_tok, post_id=post_id, reason="Contains spam links")

    response = auth_client.post(f"/moderation/posts/{post_id}/remove")
    assert response.status_code == 403, response.text

    detail = client.get(f"/posts/{post_id}")
    assert detail.status_code == 200, detail.text


def test_tc140_signed_out_caller_cannot_remove_a_reported_post(client: TestClient) -> None:
    maria_pw = strong_password()
    maria = _register(
        client,
        email=f"maria-{uuid4().hex[:8]}@example.com",
        username="maria_dev",
        display_name="Maria Dev",
        bio="Backend engineer and coffee enthusiast.",
        password=maria_pw,
    )
    maria_tok = maria["token"]

    post = _create_post(client, token=maria_tok, text="Hello world, excited to join!")
    post_id = post["id"]

    diego_pw = strong_password()
    diego = _register(
        client,
        email=f"diego-{uuid4().hex[:8]}@example.com",
        username="diego01",
        display_name="Diego",
        bio="Reader and distributed systems enthusiast.",
        password=diego_pw,
    )
    diego_tok = diego["token"]

    _report(client, token=diego_tok, post_id=post_id, reason="Contains spam links")

    assert "Authorization" not in client.headers
    response = client.post(f"/moderation/posts/{post_id}/remove")
    assert response.status_code == 401, response.text

    detail = client.get(f"/posts/{post_id}")
    assert detail.status_code == 200, detail.text


def test_tc141_removing_a_post_that_does_not_exist(admin_client: TestClient) -> None:
    response = admin_client.post("/moderation/posts/post-999999/remove")
    assert response.status_code == 404, response.text
