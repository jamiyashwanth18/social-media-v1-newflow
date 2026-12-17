"""US-019: report a post (AC-045, AC-046).

Each test registers its own members through `/auth/register`, signs in through
`/auth/login`, publishes posts through `POST /posts`, and exercises
`POST /posts/{id}/report`.
"""

from uuid import uuid4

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


def _signed_in_maria(client: TestClient) -> str:
    """Registers maria_dev and signs her in through /auth/login, returning her token."""
    suffix = uuid4().hex[:8]
    email = f"maria_dev-{suffix}@example.com"
    pw = strong_password()
    register = client.post(
        "/auth/register",
        json={
            "email": email,
            "username": "maria_dev",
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


def test_tc096_report_a_post_without_giving_a_reason(client: TestClient) -> None:
    _signed_in_maria(client)
    content = "Just shipped a new feature."

    created = client.post("/posts", json={"text": content})
    assert created.status_code == 201, created.text
    post_id = created.json()["id"]

    _signed_in_diego(client)

    reported = client.post(f"/posts/{post_id}/report", json={})

    assert reported.status_code == 201, reported.text
    body = reported.json()
    assert body["postId"] == post_id
    assert body["reason"] is None


def test_tc097_reporting_a_post_without_being_signed_in_is_rejected(
    client: TestClient,
) -> None:
    _signed_in_maria(client)
    content = "Hello world, excited to join!"

    created = client.post("/posts", json={"text": content})
    assert created.status_code == 201, created.text
    post_id = created.json()["id"]

    del client.headers["Authorization"]
    assert "Authorization" not in client.headers

    reported = client.post(f"/posts/{post_id}/report", json={})

    assert reported.status_code == 401, reported.text


def test_tc098_reporting_a_post_that_does_not_exist(client: TestClient) -> None:
    _signed_in_diego(client)

    reported = client.post("/posts/post-999999/report", json={"reason": "Inappropriate content"})

    assert reported.status_code == 404, reported.text
