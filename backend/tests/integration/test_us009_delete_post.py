"""US-009: delete my own post (AC-022, AC-023).

Each test registers its own members through `/auth/register`, signs in through
`/auth/login`, publishes posts through `POST /posts`, and exercises `DELETE
/posts/{id}` against `GET /posts/{id}` and `GET /users/{username}/posts` to check
what disappears and what is refused.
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


def test_tc067_owner_deletes_own_post_and_it_disappears_from_direct_lookup_and_own_post_list(
    client: TestClient,
) -> None:
    _signed_in_diego(client)
    content = "Post to delete for AC-022 test"

    created = client.post("/posts", json={"text": content})
    assert created.status_code == 201, created.text
    post_id = created.json()["id"]

    before = client.get(f"/users/{_USERNAME}/posts", params={"page": 1})
    assert before.status_code == 200, before.text
    before_ids = {item["id"] for item in before.json()["items"]}
    assert post_id in before_ids

    deleted = client.delete(f"/posts/{post_id}")
    assert deleted.status_code == 204, deleted.text

    direct = client.get(f"/posts/{post_id}")
    assert direct.status_code == 404, direct.text

    after = client.get(f"/users/{_USERNAME}/posts", params={"page": 1})
    assert after.status_code == 200, after.text
    after_ids = {item["id"] for item in after.json()["items"]}
    assert post_id not in after_ids


def test_tc071_deleting_an_already_deleted_post_is_refused(client: TestClient) -> None:
    _signed_in_diego(client)
    content = "Post for double delete test"

    created = client.post("/posts", json={"text": content})
    assert created.status_code == 201, created.text
    post_id = created.json()["id"]

    first = client.delete(f"/posts/{post_id}")
    assert first.status_code == 204, first.text

    second = client.delete(f"/posts/{post_id}")
    assert second.status_code == 404, second.text


def test_tc072_deleting_a_post_without_being_signed_in_is_refused(client: TestClient) -> None:
    _signed_in_diego(client)
    content = "Post for unauthorized delete test"

    created = client.post("/posts", json={"text": content})
    assert created.status_code == 201, created.text
    post_id = created.json()["id"]

    del client.headers["Authorization"]
    assert "Authorization" not in client.headers

    deleted = client.delete(f"/posts/{post_id}")
    assert deleted.status_code == 401, deleted.text

    still_there = client.get(f"/posts/{post_id}")
    assert still_there.status_code == 200, still_there.text
    assert still_there.json()["text"] == content


def test_tc073_member_cannot_delete_another_members_post(
    client: TestClient, auth_client: TestClient
) -> None:
    _signed_in_maria(client)
    content = "Hello world, excited to join!"

    created = client.post("/posts", json={"text": content})
    assert created.status_code == 201, created.text
    post_id = created.json()["id"]

    forbidden = auth_client.delete(f"/posts/{post_id}")
    assert forbidden.status_code == 403, forbidden.text

    still_there = client.get(f"/posts/{post_id}")
    assert still_there.status_code == 200, still_there.text
    assert still_there.json()["text"] == content
