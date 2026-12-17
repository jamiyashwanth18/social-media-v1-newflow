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
