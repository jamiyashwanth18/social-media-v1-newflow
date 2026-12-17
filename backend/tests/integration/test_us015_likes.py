"""US-015: like and unlike a post (AC-035, AC-036, AC-037).

Each test registers its own diego01 member through `/auth/register` and its own
maria_dev author through the same endpoint, publishes post-301 through `POST
/posts`, then exercises `POST /posts/{id}/like` and `DELETE /posts/{id}/like`,
reading the result back through `GET /posts/{id}`.
"""

from uuid import uuid4

from fastapi.testclient import TestClient

from tests.helpers import strong_password


def _register(
    client: TestClient, *, email: str, username: str, display_name: str, bio: str, password: str
) -> dict:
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


def _setup_diego_and_post_301(client: TestClient) -> tuple[str, str]:
    """Registers maria_dev and publishes post-301, then registers and signs in
    diego01. Returns (diego_token, post_id)."""
    maria_pw = strong_password()
    maria = _register(
        client,
        email=f"maria-{uuid4().hex[:8]}@example.com",
        username="maria_dev",
        display_name="Maria Dev",
        bio="Backend engineer and coffee enthusiast, building APIs by day.",
        password=maria_pw,
    )
    maria_tok = maria["token"]

    post_301 = _create_post(client, token=maria_tok, text="Hello world, excited to join!")

    diego_pw = strong_password()
    diego = _register(
        client,
        email="diego@example.com",
        username="diego01",
        display_name="Diego",
        bio="Reader and distributed systems enthusiast.",
        password=diego_pw,
    )
    diego_tok = diego["token"]

    return diego_tok, post_301["id"]


def test_tc108_like_a_post_not_yet_liked_increases_count(client: TestClient) -> None:
    diego_tok, post_id = _setup_diego_and_post_301(client)

    liked = client.post(f"/posts/{post_id}/like", headers=_auth(diego_tok))

    assert liked.status_code == 201, liked.text
    assert liked.json()["likeCount"] == 1

    fetched = client.get(f"/posts/{post_id}", headers=_auth(diego_tok))

    assert fetched.status_code == 200, fetched.text
    body = fetched.json()
    assert body["likeCount"] == 1
    assert body["likedByViewer"] is True


def test_tc110_liking_a_post_without_being_signed_in_is_rejected(client: TestClient) -> None:
    _, post_id = _setup_diego_and_post_301(client)

    response = client.post(f"/posts/{post_id}/like")

    assert response.status_code == 401, response.text


def test_tc111_liking_a_post_that_does_not_exist_fails(client: TestClient) -> None:
    diego_tok, _ = _setup_diego_and_post_301(client)

    response = client.post("/posts/post-9999/like", headers=_auth(diego_tok))

    assert response.status_code == 404, response.text


def test_tc112_unlike_a_previously_liked_post_decreases_count(client: TestClient) -> None:
    diego_tok, post_id = _setup_diego_and_post_301(client)

    liked = client.post(f"/posts/{post_id}/like", headers=_auth(diego_tok))
    assert liked.status_code == 201, liked.text

    unliked = client.delete(f"/posts/{post_id}/like", headers=_auth(diego_tok))

    assert unliked.status_code == 200, unliked.text
    assert unliked.json()["likeCount"] == 0

    fetched = client.get(f"/posts/{post_id}", headers=_auth(diego_tok))

    assert fetched.status_code == 200, fetched.text
    body = fetched.json()
    assert body["likeCount"] == 0
    assert body["likedByViewer"] is False


def test_tc114_unliking_a_post_without_being_signed_in_is_rejected(client: TestClient) -> None:
    diego_tok, post_id = _setup_diego_and_post_301(client)

    liked = client.post(f"/posts/{post_id}/like", headers=_auth(diego_tok))
    assert liked.status_code == 201, liked.text

    response = client.delete(f"/posts/{post_id}/like")

    assert response.status_code == 401, response.text


def test_tc115_unliking_a_post_never_liked_leaves_the_count_unchanged(
    client: TestClient,
) -> None:
    diego_tok, post_id = _setup_diego_and_post_301(client)

    unliked = client.delete(f"/posts/{post_id}/like", headers=_auth(diego_tok))

    assert unliked.status_code == 200, unliked.text
    assert unliked.json()["likeCount"] == 0

    fetched = client.get(f"/posts/{post_id}", headers=_auth(diego_tok))

    assert fetched.status_code == 200, fetched.text
    body = fetched.json()
    assert body["likeCount"] == 0
    assert body["likedByViewer"] is False


def test_tc116_liking_the_same_post_twice_counts_once(client: TestClient) -> None:
    diego_tok, post_id = _setup_diego_and_post_301(client)

    first = client.post(f"/posts/{post_id}/like", headers=_auth(diego_tok))
    assert first.status_code == 201, first.text
    assert first.json()["likeCount"] == 1

    second = client.post(f"/posts/{post_id}/like", headers=_auth(diego_tok))
    assert second.status_code == 200, second.text
    assert second.json()["likeCount"] == 1

    fetched = client.get(f"/posts/{post_id}", headers=_auth(diego_tok))

    assert fetched.status_code == 200, fetched.text
    body = fetched.json()
    assert body["likeCount"] == 1
    assert body["likedByViewer"] is True
