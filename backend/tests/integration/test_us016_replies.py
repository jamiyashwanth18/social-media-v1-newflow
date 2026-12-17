"""US-016: reply to a post (AC-038, AC-039).

POST /posts/{id}/replies lets a signed-in member reply to a post with plain text
within the character limit; the created reply shows the replier's username and
its creation time, and also appears in GET /posts/{id}/replies, the post's public
list of replies (US-010, US-016). An empty or over-limit reply is rejected (422)
by `ReplyCreateRequest` itself (AC-039).
"""

from uuid import uuid4

from fastapi.testclient import TestClient

from tests.helpers import strong_password

_MARIA_USERNAME = "maria_dev"
_DIEGO_USERNAME = "diego01"
_DIEGO_EMAIL = "diego@example.com"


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


def _maria_post(client: TestClient) -> str:
    """Registers maria_dev and publishes post-301, returning its id."""
    pw = strong_password()
    suffix = uuid4().hex[:8]
    _register(
        client,
        email=f"maria-{suffix}@example.com",
        username=_MARIA_USERNAME,
        display_name="Maria Dev",
        bio="Backend engineer and coffee enthusiast.",
        password=pw,
    )
    tok = _login(client, email=f"maria-{suffix}@example.com", password=pw)
    created = client.post(
        "/posts", json={"text": "Hello world, excited to join!"}, headers=_auth(tok)
    )
    assert created.status_code == 201, created.text
    return created.json()["id"]


def _diego_token(client: TestClient) -> str:
    """Registers diego01 and signs him in, returning his token."""
    pw = strong_password()
    _register(
        client,
        email=_DIEGO_EMAIL,
        username=_DIEGO_USERNAME,
        display_name="Diego",
        bio="Reader and distributed systems enthusiast.",
        password=pw,
    )
    return _login(client, email=_DIEGO_EMAIL, password=pw)


def test_tc082_reply_within_the_character_limit_is_created_and_appears_under_the_post(
    client: TestClient,
) -> None:
    post_id = _maria_post(client)
    tok = _diego_token(client)
    content = "Great point, thanks for sharing!"

    created = client.post(f"/posts/{post_id}/replies", json={"text": content}, headers=_auth(tok))

    assert created.status_code == 201, created.text
    created_body = created.json()
    assert created_body["text"] == content
    assert created_body["authorUsername"] == _DIEGO_USERNAME
    assert created_body["publishedAt"]

    replies = client.get(f"/posts/{post_id}/replies", params={"page": 1})
    assert replies.status_code == 200, replies.text
    items = replies.json()["items"]
    match = next((item for item in items if item["id"] == created_body["id"]), None)
    assert match is not None, items
    assert match["text"] == content
    assert match["authorUsername"] == _DIEGO_USERNAME
    assert match["publishedAt"] == created_body["publishedAt"]


def test_tc084_replying_without_being_signed_in_is_rejected(client: TestClient) -> None:
    post_id = _maria_post(client)
    assert "Authorization" not in client.headers

    response = client.post(
        f"/posts/{post_id}/replies",
        json={"text": "Trying to reply without signing in"},
    )

    assert response.status_code == 401, response.text

    replies = client.get(f"/posts/{post_id}/replies", params={"page": 1})
    assert replies.status_code == 200, replies.text
    assert replies.json()["items"] == []


def test_tc085_submitting_an_empty_reply_is_rejected(client: TestClient) -> None:
    post_id = _maria_post(client)
    tok = _diego_token(client)

    response = client.post(f"/posts/{post_id}/replies", json={"text": ""}, headers=_auth(tok))

    assert response.status_code == 422, response.text
    body = response.json()
    fields = {str(item["loc"][-1]) for item in body["detail"]}
    assert "text" in fields

    replies = client.get(f"/posts/{post_id}/replies", params={"page": 1})
    assert replies.status_code == 200, replies.text
    assert replies.json()["items"] == []


def test_tc086_submitting_a_reply_over_the_character_limit_is_rejected(
    client: TestClient,
) -> None:
    post_id = _maria_post(client)
    tok = _diego_token(client)
    content = ("Lorem ipsum dolor sit amet " * 40)[:1000]
    assert len(content) > 280

    response = client.post(f"/posts/{post_id}/replies", json={"text": content}, headers=_auth(tok))

    assert response.status_code == 422, response.text
    body = response.json()
    fields = {str(item["loc"][-1]) for item in body["detail"]}
    assert "text" in fields

    replies = client.get(f"/posts/{post_id}/replies", params={"page": 1})
    assert replies.status_code == 200, replies.text
    assert replies.json()["items"] == []
