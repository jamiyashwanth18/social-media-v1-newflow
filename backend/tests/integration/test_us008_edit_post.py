"""US-008: edit my own post (AC-020, AC-021).

Each test registers its own members through `/auth/register`, signs them in through
`/auth/login`, publishes a post through `POST /posts`, then exercises
`PATCH /posts/{id}` and reads the result back through `GET /posts/{id}`.
"""

from fastapi.testclient import TestClient

from tests.helpers import strong_password

_DIEGO_USERNAME = "diego01"
_DIEGO_EMAIL = "diego@example.com"
_MARIA_USERNAME = "maria_dev"
_MARIA_EMAIL = "maria@example.com"


def _register_and_sign_in(client: TestClient, *, username: str, email: str) -> str:
    """Registers a member and signs them in through /auth/login, returning the token."""
    pw = strong_password()
    register = client.post(
        "/auth/register",
        json={
            "email": email,
            "username": username,
            "displayName": username,
            "bio": "A member of this community.",
            "password": pw,
        },
    )
    assert register.status_code == 201, register.text

    login = client.post("/auth/login", json={"email": email, "password": pw})
    assert login.status_code == 200, login.text
    return login.json()["token"]


def test_tc051_owner_edits_own_post_within_limit_and_it_is_marked_edited(
    client: TestClient,
) -> None:
    tok = _register_and_sign_in(client, username=_DIEGO_USERNAME, email=_DIEGO_EMAIL)
    client.headers["Authorization"] = f"Bearer {tok}"

    created = client.post("/posts", json={"text": "Original launch announcement for my app"})
    assert created.status_code == 201, created.text
    post_id = created.json()["id"]

    new_text = "Updated launch announcement, now live!"
    edited = client.patch(f"/posts/{post_id}", json={"text": new_text})

    assert edited.status_code == 200, edited.text
    edited_body = edited.json()
    assert edited_body["text"] == new_text
    assert edited_body["isEdited"] is True

    fetched = client.get(f"/posts/{post_id}")
    assert fetched.status_code == 200, fetched.text
    fetched_body = fetched.json()
    assert fetched_body["text"] == new_text
    assert fetched_body["isEdited"] is True


def test_tc053_edit_rejected_when_new_text_exceeds_the_character_limit(client: TestClient) -> None:
    tok = _register_and_sign_in(client, username=_DIEGO_USERNAME, email=_DIEGO_EMAIL)
    client.headers["Authorization"] = f"Bearer {tok}"

    original_text = "Original launch announcement for my app"
    created = client.post("/posts", json={"text": original_text})
    assert created.status_code == 201, created.text
    post_id = created.json()["id"]

    over_limit_text = "x" * 501
    response = client.patch(f"/posts/{post_id}", json={"text": over_limit_text})

    assert response.status_code == 422, response.text
    body = response.json()
    fields = {str(item["loc"][-1]) for item in body["detail"]}
    assert "text" in fields

    fetched = client.get(f"/posts/{post_id}")
    assert fetched.status_code == 200, fetched.text
    fetched_body = fetched.json()
    assert fetched_body["text"] == original_text
    assert fetched_body["isEdited"] is False


def test_tc055_non_owner_cannot_edit_another_members_post(client: TestClient) -> None:
    maria_tok = _register_and_sign_in(client, username=_MARIA_USERNAME, email=_MARIA_EMAIL)
    client.headers["Authorization"] = f"Bearer {maria_tok}"

    maria_text = "Hello world, excited to join!"
    created = client.post("/posts", json={"text": maria_text})
    assert created.status_code == 201, created.text
    post_id = created.json()["id"]

    diego_tok = _register_and_sign_in(client, username=_DIEGO_USERNAME, email=_DIEGO_EMAIL)
    client.headers["Authorization"] = f"Bearer {diego_tok}"

    response = client.patch(
        f"/posts/{post_id}", json={"text": "Trying to change someone else's post"}
    )

    assert response.status_code == 403, response.text

    fetched = client.get(f"/posts/{post_id}")
    assert fetched.status_code == 200, fetched.text
    assert fetched.json()["text"] == maria_text


def test_tc057_edit_request_without_signing_in_is_refused(client: TestClient) -> None:
    maria_tok = _register_and_sign_in(client, username=_MARIA_USERNAME, email=_MARIA_EMAIL)
    client.headers["Authorization"] = f"Bearer {maria_tok}"

    maria_text = "Hello world, excited to join!"
    created = client.post("/posts", json={"text": maria_text})
    assert created.status_code == 201, created.text
    post_id = created.json()["id"]

    del client.headers["Authorization"]

    response = client.patch(f"/posts/{post_id}", json={"text": "Unauthorized edit attempt"})

    assert response.status_code == 401, response.text

    fetched = client.get(f"/posts/{post_id}")
    assert fetched.status_code == 200, fetched.text
    assert fetched.json()["text"] == maria_text
