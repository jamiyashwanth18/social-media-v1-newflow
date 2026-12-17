"""US-007: publish a short plain-text thought (AC-017, AC-018, AC-019).

Each test registers its own diego01-like member through `/auth/register` (the
contract's only way to create an account), signs in through `/auth/login` as the
case steps describe, then exercises `POST /posts` and reads the result back through
`GET /users/{username}/posts`.
"""

from fastapi.testclient import TestClient

from tests.helpers import strong_password

_USERNAME = "diego01"
_EMAIL = "diego@example.com"


def _signed_in_diego(client: TestClient) -> str:
    """Registers diego01 and signs him in through /auth/login, returning his token."""
    pw = strong_password()
    register = client.post(
        "/auth/register",
        json={
            "email": _EMAIL,
            "username": _USERNAME,
            "displayName": "Diego",
            "bio": "Reader and distributed systems enthusiast.",
            "password": pw,
        },
    )
    assert register.status_code == 201, register.text

    login = client.post("/auth/login", json={"email": _EMAIL, "password": pw})
    assert login.status_code == 200, login.text
    tok = login.json()["token"]
    client.headers["Authorization"] = f"Bearer {tok}"
    return tok


def test_tc038_publish_a_post_within_the_character_limit(client: TestClient) -> None:
    _signed_in_diego(client)
    content = "Just finished reading a great book on distributed systems!"

    created = client.post("/posts", json={"text": content})

    assert created.status_code == 201, created.text
    created_body = created.json()
    assert created_body["text"] == content
    assert created_body["publishedAt"]

    posts = client.get(f"/users/{_USERNAME}/posts", params={"page": 1})
    assert posts.status_code == 200, posts.text
    items = posts.json()["items"]
    match = next((item for item in items if item["id"] == created_body["id"]), None)
    assert match is not None, items
    assert match["text"] == content
    assert match["publishedAt"] == created_body["publishedAt"]


def test_tc040_publish_a_post_exactly_at_the_character_limit(client: TestClient) -> None:
    _signed_in_diego(client)
    content = "x" * 500

    created = client.post("/posts", json={"text": content})

    assert created.status_code == 201, created.text
    created_body = created.json()
    assert created_body["text"] == content
    assert len(created_body["text"]) == 500

    posts = client.get(f"/users/{_USERNAME}/posts", params={"page": 1})
    assert posts.status_code == 200, posts.text
    items = posts.json()["items"]
    match = next((item for item in items if item["id"] == created_body["id"]), None)
    assert match is not None, items
    assert match["text"] == content


def test_tc041_reject_a_post_longer_than_the_character_limit(client: TestClient) -> None:
    _signed_in_diego(client)
    content = "x" * 501

    response = client.post("/posts", json={"text": content})

    assert response.status_code == 422, response.text
    body = response.json()
    fields = {str(item["loc"][-1]) for item in body["detail"]}
    assert "text" in fields

    posts = client.get(f"/users/{_USERNAME}/posts", params={"page": 1})
    assert posts.status_code == 200, posts.text
    assert posts.json()["items"] == []


def test_tc043_reject_an_empty_post(client: TestClient) -> None:
    _signed_in_diego(client)

    response = client.post("/posts", json={"text": ""})

    assert response.status_code == 422, response.text
    body = response.json()
    fields = {str(item["loc"][-1]) for item in body["detail"]}
    assert "text" in fields

    posts = client.get(f"/users/{_USERNAME}/posts", params={"page": 1})
    assert posts.status_code == 200, posts.text
    assert posts.json()["items"] == []
