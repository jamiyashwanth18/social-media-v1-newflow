"""US-020: review the moderation report queue (AC-047, AC-048).

Each test registers its own members through `/auth/register`, signs in through
`/auth/login`, publishes posts and reports through the Post API, and exercises
`GET /moderation/reports` with the `admin_client`/`auth_client` fixtures (an
admin/moderator and a regular member, signed in by the kit) alongside the plain
`client` fixture, which shares the same database transaction within one test.
"""

from uuid import uuid4

from fastapi.testclient import TestClient

from tests.helpers import strong_password

_DIEGO_USERNAME = "diego01"
_DIEGO_EMAIL = "diego@example.com"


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


def test_tc095_report_a_post_with_a_reason_is_recorded_and_queued(
    client: TestClient, admin_client: TestClient
) -> None:
    _signed_in_maria(client)
    content = "Hello world, excited to join!"
    created = client.post("/posts", json={"text": content})
    assert created.status_code == 201, created.text
    post_id = created.json()["id"]

    _signed_in_diego(client)
    reported = client.post(f"/posts/{post_id}/report", json={"reason": "Contains spam links"})
    assert reported.status_code == 201, reported.text

    queue = admin_client.get("/moderation/reports", params={"page": 1})
    assert queue.status_code == 200, queue.text
    items = queue.json()["items"]
    matching = [item for item in items if item["postId"] == post_id]
    assert len(matching) == 1
    assert matching[0]["reporterUsername"] == _DIEGO_USERNAME
    assert matching[0]["reason"] == "Contains spam links"


def test_tc100_reporting_the_same_post_twice_does_not_duplicate_the_report(
    client: TestClient, admin_client: TestClient
) -> None:
    _signed_in_maria(client)
    content = "Hello world, excited to join!"
    created = client.post("/posts", json={"text": content})
    assert created.status_code == 201, created.text
    post_id = created.json()["id"]

    _signed_in_diego(client)
    first = client.post(f"/posts/{post_id}/report", json={"reason": "Contains spam links"})
    assert first.status_code == 201, first.text

    second = client.post(f"/posts/{post_id}/report", json={"reason": "Still spam"})
    assert second.status_code == 201, second.text

    queue = admin_client.get("/moderation/reports", params={"page": 1})
    assert queue.status_code == 200, queue.text
    items = queue.json()["items"]
    matching = [
        item
        for item in items
        if item["postId"] == post_id and item["reporterUsername"] == _DIEGO_USERNAME
    ]
    assert len(matching) == 1


def test_tc118_moderator_views_the_report_queue_with_full_details(
    client: TestClient, admin_client: TestClient
) -> None:
    _signed_in_maria(client)
    content = "Hello world, excited to join!"
    created = client.post("/posts", json={"text": content})
    assert created.status_code == 201, created.text
    post_id = created.json()["id"]

    _signed_in_diego(client)
    reported = client.post(f"/posts/{post_id}/report", json={"reason": "Contains spam links"})
    assert reported.status_code == 201, reported.text

    queue = admin_client.get("/moderation/reports", params={"page": 1})
    assert queue.status_code == 200, queue.text
    items = queue.json()["items"]
    matching = [item for item in items if item["postId"] == post_id]
    assert len(matching) == 1
    entry = matching[0]
    assert entry["postText"] == content
    assert entry["reporterUsername"] == _DIEGO_USERNAME
    assert entry["reason"] == "Contains spam links"


def test_tc120_regular_member_is_refused_access_to_the_report_queue(
    auth_client: TestClient,
) -> None:
    response = auth_client.get("/moderation/reports", params={"page": 1})
    assert response.status_code == 403, response.text


def test_tc121_signed_out_caller_cannot_fetch_the_report_queue(client: TestClient) -> None:
    assert "Authorization" not in client.headers
    response = client.get("/moderation/reports", params={"page": 1})
    assert response.status_code == 401, response.text
