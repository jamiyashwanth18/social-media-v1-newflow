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


# US-005: see follower and following counts on a profile (AC-013, AC-014).
#
# These tests make their own members through `/auth/register` (the contract's only way
# to create one, and the only way to get a session token for each), then build the
# follower/following relationships through `POST /users/{id}/follow` (US-011's
# endpoint), since this story's contract only reads the counts, never writes them.
# `GET /users/{username}` is then read back to check the counts it reports.


def _register_and_login(
    client: TestClient, *, username: str, display_name: str, bio: str
) -> tuple[dict, str]:
    """Registers a member and returns their user record and session token, without
    leaving the client signed in as them."""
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
    body = response.json()
    return body["user"], body["token"]


def _seed_nina_with_relationships(client: TestClient) -> dict:
    """Registers nina_dev, has leo_k, ana_p and tom_r follow her, and has her follow
    ivy_s and carl_w, per TC-045's preconditions. Returns nina's user record, and
    leaves the client signed out."""
    nina, nina_token = _register_and_login(
        client,
        username="nina_dev",
        display_name="Nina Dev",
        bio="Open source maintainer.",
    )
    nina_id = nina["id"]

    for username, display_name in (
        ("leo_k", "Leo K"),
        ("ana_p", "Ana P"),
        ("tom_r", "Tom R"),
    ):
        _, follower_token = _register_and_login(
            client, username=username, display_name=display_name, bio="Member."
        )
        client.headers["Authorization"] = f"Bearer {follower_token}"
        follow = client.post(f"/users/{nina_id}/follow")
        assert follow.status_code == 201, follow.text

    followed_ids = []
    for username, display_name in (("ivy_s", "Ivy S"), ("carl_w", "Carl W")):
        followed, _ = _register_and_login(
            client, username=username, display_name=display_name, bio="Member."
        )
        followed_ids.append(followed["id"])

    client.headers["Authorization"] = f"Bearer {nina_token}"
    for followed_id in followed_ids:
        follow = client.post(f"/users/{followed_id}/follow")
        assert follow.status_code == 201, follow.text

    del client.headers["Authorization"]
    return nina


def test_tc045_profile_shows_correct_follower_and_following_counts(
    client: TestClient,
) -> None:
    _seed_nina_with_relationships(client)

    response = client.get("/users/nina_dev")
    assert response.status_code == 200, response.text
    body = response.json()
    assert body["username"] == "nina_dev"
    assert body["followersCount"] == 3
    assert body["followingCount"] == 2


def test_tc046_profile_shows_zero_counts_when_there_are_no_relationships(
    client: TestClient,
) -> None:
    _register_and_login(client, username="zara_q", display_name="Zara Q", bio="New member.")

    response = client.get("/users/zara_q")
    assert response.status_code == 200, response.text
    body = response.json()
    assert body["followersCount"] == 0
    assert body["followingCount"] == 0


def test_tc048_follower_count_increases_after_a_follow_and_reload(
    client: TestClient, auth_client: TestClient
) -> None:
    nina = _seed_nina_with_relationships(client)
    nina_id = nina["id"]

    baseline = client.get("/users/nina_dev")
    assert baseline.status_code == 200, baseline.text
    assert baseline.json()["followersCount"] == 3

    follow = auth_client.post(f"/users/{nina_id}/follow")
    assert follow.status_code == 201, follow.text

    after = client.get("/users/nina_dev")
    assert after.status_code == 200, after.text
    assert after.json()["followersCount"] == 4


# US-012: unfollow a member (AC-028).
#
# DELETE /users/{id}/follow lets a signed-in member stop following another member's
# account, identified by the `id` the register/login responses carry (not the
# username). GET /users/{username} reports the follower count these tests check
# before and after each call. These tests make their own members through
# `/auth/register`, since no endpoint of this story's contract creates a follow
# relationship for them: they build it themselves through `POST /users/{id}/follow`.


def test_tc049_follower_count_decreases_after_an_unfollow_and_reload(
    client: TestClient,
) -> None:
    nina = _seed_nina_with_relationships(client)
    nina_id = nina["id"]

    # alice_w follows nina_dev, in addition to leo_k, ana_p, tom_r already following
    # her, giving a baseline follower count of 4. Calls are made one after another on
    # the shared client, swapping the Authorization header between each signed-in
    # member, since this test uses one database connection.
    alice, alice_token = _register_and_login(
        client, username="alice_w", display_name="Alice W", bio="Member."
    )
    client.headers["Authorization"] = f"Bearer {alice_token}"
    follow_alice = client.post(f"/users/{nina_id}/follow")
    assert follow_alice.status_code == 201, follow_alice.text
    del client.headers["Authorization"]

    baseline = client.get("/users/nina_dev")
    assert baseline.status_code == 200, baseline.text
    assert baseline.json()["followersCount"] == 4

    client.headers["Authorization"] = f"Bearer {alice_token}"
    unfollow = client.delete(f"/users/{nina_id}/follow")
    assert unfollow.status_code == 204, unfollow.text
    del client.headers["Authorization"]

    after = client.get("/users/nina_dev")
    assert after.status_code == 200, after.text
    assert after.json()["followersCount"] == 3


def test_tc030_unfollow_is_rejected_when_no_valid_session_token_is_sent(
    client: TestClient, auth_client: TestClient
) -> None:
    maria, _ = _register_and_login(
        client, username="maria_dev", display_name="Maria Dev", bio="Member."
    )
    maria_id = maria["id"]

    follow = auth_client.post(f"/users/{maria_id}/follow")
    assert follow.status_code == 201, follow.text

    baseline = client.get("/users/maria_dev")
    assert baseline.status_code == 200, baseline.text
    assert baseline.json()["followersCount"] == 1

    assert "Authorization" not in client.headers
    unfollow = client.delete(f"/users/{maria_id}/follow")
    assert unfollow.status_code == 401, unfollow.text

    after = client.get("/users/maria_dev")
    assert after.status_code == 200, after.text
    assert after.json()["followersCount"] == 1


def test_tc031_unfollowing_a_member_not_currently_followed_leaves_follower_count_unchanged(
    client: TestClient, auth_client: TestClient
) -> None:
    maria, _ = _register_and_login(
        client, username="maria_dev", display_name="Maria Dev", bio="Member."
    )
    maria_id = maria["id"]

    # liam_fox is the auth_client fixture's signed-in user: it does not follow
    # maria_dev, so maria_dev's follower count starts at 0.
    baseline = client.get("/users/maria_dev")
    assert baseline.status_code == 200, baseline.text
    assert baseline.json()["followersCount"] == 0

    unfollow = auth_client.delete(f"/users/{maria_id}/follow")
    assert unfollow.status_code == 204, unfollow.text
    assert unfollow.text == "" or unfollow.content == b""

    after = client.get("/users/maria_dev")
    assert after.status_code == 200, after.text
    assert after.json()["followersCount"] == 0
