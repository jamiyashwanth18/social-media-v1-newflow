"""US-004: view a public member profile and their posts (AC-011, AC-012).

The profile and its posts are public: a visitor with no session token sees the same
thing a signed-in member does. These tests make their own member through
`/auth/register` (the only endpoint the contract gives for it), then give that member
posts directly in the database, since no endpoint of this story's contract creates a
post. Read them back through GET /users/{username} and GET /users/{username}/posts.
"""

from datetime import UTC, datetime, timedelta
from uuid import uuid4

from fastapi.testclient import TestClient
from sqlalchemy import text
from sqlalchemy.orm import Session

from tests.helpers import strong_password


def _register_member(client: TestClient, *, username: str, display_name: str, bio: str) -> dict:
    suffix = uuid4().hex[:8]
    response = client.post(
        "/auth/register",
        json={
            "email": f"{username}-{suffix}@example.com",
            "username": username,
            "displayName": display_name,
            "bio": bio,
            "password": strong_password(),
        },
    )
    assert response.status_code == 201, response.text
    return response.json()["user"]


def _give_posts(db_session: Session, *, author_id: str, posts: list[dict]) -> None:
    """Insert posts for a member directly: this story's contract only reads them."""
    now = datetime.now(UTC)
    for offset, post in enumerate(posts):
        db_session.execute(
            text(
                "INSERT INTO posts (id, author_id, content, created_at) "
                "VALUES (:id, :author_id, :content, :created_at)"
            ),
            {
                "id": post["id"],
                "author_id": author_id,
                "content": post["text"],
                "created_at": now - timedelta(minutes=len(posts) - offset),
            },
        )
    db_session.flush()


def _seed_maria(client: TestClient, db_session: Session) -> dict:
    user = _register_member(
        client,
        username="maria_dev",
        display_name="Maria Dev",
        bio="Backend engineer and coffee enthusiast, building APIs by day.",
    )
    _give_posts(
        db_session,
        author_id=user["id"],
        posts=[
            {"id": "post-301", "text": "Hello world, excited to join!"},
            {"id": "post-302", "text": "Just shipped a new feature."},
        ],
    )
    return user


def test_tc001_public_profile_and_posts_return_correctly_for_an_existing_member(
    client: TestClient, db_session: Session
) -> None:
    _seed_maria(client, db_session)

    profile = client.get("/users/maria_dev")
    assert profile.status_code == 200, profile.text
    body = profile.json()
    assert body["username"] == "maria_dev"
    assert body["displayName"] == "Maria Dev"
    assert body["bio"] == "Backend engineer and coffee enthusiast, building APIs by day."

    posts = client.get("/users/maria_dev/posts", params={"page": 1})
    assert posts.status_code == 200, posts.text
    items = posts.json()["items"]
    ids = [item["id"] for item in items]
    assert "post-301" in ids
    assert "post-302" in ids
    assert ids.index("post-302") < ids.index("post-301")


def test_tc002_profile_lookup_fails_for_a_username_that_does_not_exist(
    client: TestClient,
) -> None:
    response = client.get("/users/ghost_user_404")

    assert response.status_code == 404, response.text


def test_tc004_profile_and_posts_are_reachable_without_any_authentication(
    client: TestClient, db_session: Session
) -> None:
    _seed_maria(client, db_session)
    assert "Authorization" not in client.headers

    profile = client.get("/users/maria_dev")
    assert profile.status_code == 200, profile.text
    body = profile.json()
    assert body["username"] == "maria_dev"
    assert body["displayName"] == "Maria Dev"
    assert body["bio"] == "Backend engineer and coffee enthusiast, building APIs by day."

    posts = client.get("/users/maria_dev/posts", params={"page": 1})
    assert posts.status_code == 200, posts.text
    items = posts.json()["items"]
    ids = [item["id"] for item in items]
    assert ids == ["post-302", "post-301"]


# US-006: edit my own profile details (AC-015, AC-016).
#
# These tests sign in as jordan_lee, the member the cases describe, through
# `/auth/register` (the contract's only way to create one with a chosen username), then
# exercise `PATCH /account/profile` and read the result back through the public
# `GET /users/{username}` this story's PATCH is meant to change.


def _register_jordan(client: TestClient) -> str:
    """Registers jordan_lee with the cases' starting display name and bio, signs the
    client in, and returns the session token."""
    response = client.post(
        "/auth/register",
        json={
            "email": f"jordan_lee-{uuid4().hex[:8]}@example.com",
            "username": "jordan_lee",
            "displayName": "Jordan Lee",
            "bio": "Loves cycling and open source.",
            "password": strong_password(),
        },
    )
    assert response.status_code == 201, response.text
    return response.json()["token"]


def test_tc023_update_display_name_and_bio_and_confirm_they_appear_on_the_public_profile(
    client: TestClient,
) -> None:
    tok = _register_jordan(client)
    client.headers["Authorization"] = f"Bearer {tok}"

    updated = client.patch(
        "/account/profile",
        json={
            "displayName": "Jordan L. Lee",
            "bio": "Full-stack developer, cyclist, and open source contributor.",
        },
    )
    assert updated.status_code == 200, updated.text
    body = updated.json()
    assert body["displayName"] == "Jordan L. Lee"
    assert body["bio"] == "Full-stack developer, cyclist, and open source contributor."

    profile = client.get("/users/jordan_lee")
    assert profile.status_code == 200, profile.text
    profile_body = profile.json()
    assert profile_body["displayName"] == "Jordan L. Lee"
    assert profile_body["bio"] == "Full-stack developer, cyclist, and open source contributor."


def test_tc024_reject_profile_edit_when_not_signed_in(client: TestClient) -> None:
    assert "Authorization" not in client.headers

    response = client.patch(
        "/account/profile",
        json={
            "displayName": "Someone New",
            "bio": "Trying to edit without signing in, no Authorization header sent",
        },
    )

    assert response.status_code == 401, response.text


def test_tc026_reject_a_bio_that_is_longer_than_the_allowed_length(client: TestClient) -> None:
    tok = _register_jordan(client)
    client.headers["Authorization"] = f"Bearer {tok}"
    long_bio = "Lorem ipsum dolor sit amet " * 40  # well over 280 characters

    response = client.patch("/account/profile", json={"bio": long_bio})

    assert response.status_code == 422, response.text

    profile = client.get("/users/jordan_lee")
    assert profile.status_code == 200, profile.text
    assert profile.json()["bio"] == "Loves cycling and open source."
