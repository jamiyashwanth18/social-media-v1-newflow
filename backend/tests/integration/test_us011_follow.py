"""US-011: follow another member (AC-026, AC-027).

POST /users/{id}/follow lets a signed-in member follow another member's account,
identified by the `id` MemberRead/RegisterResponse carries (not the username).
GET /users/{username} reports the follower count these tests check before and
after each call.
"""

from uuid import uuid4

from fastapi.testclient import TestClient

from tests.helpers import strong_password


def _register_member(client: TestClient, *, username: str) -> dict:
    """Make a member through the public endpoint this contract gives for it."""
    suffix = uuid4().hex[:8]
    response = client.post(
        "/auth/register",
        json={
            "email": f"{username}-{suffix}@example.com",
            "username": username,
            "displayName": "Maria Dev",
            "bio": "Backend engineer and coffee enthusiast.",
            "password": strong_password(),
        },
    )
    assert response.status_code == 201, response.text
    return response.json()["user"]


def test_tc032_follow_another_member_succeeds_and_follower_count_increases(
    client: TestClient, auth_client: TestClient
) -> None:
    maria = _register_member(client, username="maria_dev")
    maria_id = maria["id"]

    baseline = client.get("/users/maria_dev")
    assert baseline.status_code == 200, baseline.text
    baseline_count = baseline.json()["followersCount"]

    follow = auth_client.post(f"/users/{maria_id}/follow")
    assert follow.status_code == 201, follow.text
    assert follow.json()["followedUserId"] == maria_id

    after = client.get("/users/maria_dev")
    assert after.status_code == 200, after.text
    assert after.json()["followersCount"] == baseline_count + 1


def test_tc033_following_an_already_followed_member_is_rejected_as_a_conflict(
    client: TestClient, auth_client: TestClient
) -> None:
    maria = _register_member(client, username="maria_dev")
    maria_id = maria["id"]

    first = auth_client.post(f"/users/{maria_id}/follow")
    assert first.status_code == 201, first.text

    after_first = client.get("/users/maria_dev")
    assert after_first.status_code == 200, after_first.text
    count_after_first = after_first.json()["followersCount"]

    again = auth_client.post(f"/users/{maria_id}/follow")
    assert again.status_code == 409, again.text

    after_second = client.get("/users/maria_dev")
    assert after_second.status_code == 200, after_second.text
    assert after_second.json()["followersCount"] == count_after_first


def test_tc035_follow_attempt_without_a_valid_session_is_rejected(
    client: TestClient,
) -> None:
    maria = _register_member(client, username="maria_dev")
    maria_id = maria["id"]

    baseline = client.get("/users/maria_dev")
    assert baseline.status_code == 200, baseline.text
    baseline_count = baseline.json()["followersCount"]

    assert "Authorization" not in client.headers
    follow = client.post(f"/users/{maria_id}/follow")
    assert follow.status_code == 401, follow.text

    after = client.get("/users/maria_dev")
    assert after.status_code == 200, after.text
    assert after.json()["followersCount"] == baseline_count


def test_tc036_attempting_to_follow_own_profile_is_rejected(
    auth_client: TestClient,
) -> None:
    me = auth_client.get("/auth/me")
    assert me.status_code == 200, me.text
    own_id = me.json()["id"]

    follow = auth_client.post(f"/users/{own_id}/follow")
    assert follow.status_code == 400, follow.text
