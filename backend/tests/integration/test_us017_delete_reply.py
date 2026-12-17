"""US-017: delete my own reply (AC-040, AC-041).

Each test registers its own members through `/auth/register`, signs in through
`/auth/login`, publishes a post and reply through `POST /posts` and `POST
/posts/{id}/replies`, and exercises `DELETE /replies/{id}` against `GET
/posts/{id}/replies` to check what disappears and what is refused.
"""

from uuid import uuid4

from fastapi.testclient import TestClient

from tests.helpers import strong_password

_DIEGO_USERNAME = "diego01"
_DIEGO_EMAIL = "diego@example.com"
_MARIA_USERNAME = "maria_dev"


def _signed_in_diego(client: TestClient) -> str:
    """Registers diego01 and signs him in through /auth/login, returning his token."""
    pw = strong_password()
    register = client.post(
        "/auth/register",
        json={
            "email": _DIEGO_EMAIL,
            "username": _DIEGO_USERNAME,
            "displayName": "Diego",
            "bio": "Reader and distributed systems enthusiast.",
            "password": pw,
        },
    )
    assert register.status_code == 201, register.text

    login = client.post("/auth/login", json={"email": _DIEGO_EMAIL, "password": pw})
    assert login.status_code == 200, login.text
    tok = login.json()["token"]
    client.headers["Authorization"] = f"Bearer {tok}"
    return tok


def _signed_in_maria(client: TestClient) -> str:
    """Registers maria_dev and signs her in through /auth/login, returning her token."""
    suffix = uuid4().hex[:8]
    email = f"maria_dev-{suffix}@example.com"
    pw = strong_password()
    register = client.post(
        "/auth/register",
        json={
            "email": email,
            "username": _MARIA_USERNAME,
            "displayName": "Maria Dev",
            "bio": "Backend engineer and coffee enthusiast.",
            "password": pw,
        },
    )
    assert register.status_code == 201, register.text

    login = client.post("/auth/login", json={"email": email, "password": pw})
    assert login.status_code == 200, login.text
    tok = login.json()["token"]
    client.headers["Authorization"] = f"Bearer {tok}"
    return tok


def test_tc089_owner_deletes_own_reply_successfully(client: TestClient) -> None:
    _signed_in_diego(client)

    post = client.post("/posts", json={"text": "Original launch announcement for my app"})
    assert post.status_code == 201, post.text
    post_id = post.json()["id"]

    created = client.post(f"/posts/{post_id}/replies", json={"text": "Great points on this post!"})
    assert created.status_code == 201, created.text
    reply_id = created.json()["id"]

    deleted = client.delete(f"/replies/{reply_id}")
    assert deleted.status_code == 204, deleted.text

    replies = client.get(f"/posts/{post_id}/replies", params={"page": 1})
    assert replies.status_code == 200, replies.text
    ids = {item["id"] for item in replies.json()["items"]}
    assert reply_id not in ids


def test_tc090_delete_reply_without_signing_in_is_refused(client: TestClient) -> None:
    _signed_in_diego(client)

    post = client.post("/posts", json={"text": "Original launch announcement for my app"})
    assert post.status_code == 201, post.text
    post_id = post.json()["id"]

    created = client.post(f"/posts/{post_id}/replies", json={"text": "A reply to delete"})
    assert created.status_code == 201, created.text
    reply_id = created.json()["id"]

    del client.headers["Authorization"]
    assert "Authorization" not in client.headers

    deleted = client.delete(f"/replies/{reply_id}")
    assert deleted.status_code == 401, deleted.text

    replies = client.get(f"/posts/{post_id}/replies", params={"page": 1})
    assert replies.status_code == 200, replies.text
    ids = {item["id"] for item in replies.json()["items"]}
    assert reply_id in ids


def test_tc091_deleting_an_already_deleted_reply_fails(client: TestClient) -> None:
    _signed_in_diego(client)

    post = client.post("/posts", json={"text": "Original launch announcement for my app"})
    assert post.status_code == 201, post.text
    post_id = post.json()["id"]

    created = client.post(f"/posts/{post_id}/replies", json={"text": "Reply to delete twice"})
    assert created.status_code == 201, created.text
    reply_id = created.json()["id"]

    first = client.delete(f"/replies/{reply_id}")
    assert first.status_code == 204, first.text

    second = client.delete(f"/replies/{reply_id}")
    assert second.status_code == 404, second.text


def test_tc093_member_cannot_delete_another_members_reply(
    client: TestClient, auth_client: TestClient
) -> None:
    _signed_in_maria(client)

    post = client.post("/posts", json={"text": "Hello world, excited to join!"})
    assert post.status_code == 201, post.text
    post_id = post.json()["id"]

    created = client.post(f"/posts/{post_id}/replies", json={"text": "Interesting read!"})
    assert created.status_code == 201, created.text
    reply_id = created.json()["id"]

    forbidden = auth_client.delete(f"/replies/{reply_id}")
    assert forbidden.status_code == 403, forbidden.text

    replies = client.get(f"/posts/{post_id}/replies", params={"page": 1})
    assert replies.status_code == 200, replies.text
    ids = {item["id"] for item in replies.json()["items"]}
    assert reply_id in ids
