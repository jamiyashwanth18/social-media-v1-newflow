"""US-014: browse recent posts in the explore timeline (AC-032, AC-033, AC-034).

GET /feed/explore returns recent public posts across the whole service, newest
first, regardless of who the caller follows, open to signed-in members and
signed-out visitors alike, 20 posts per page with `nextPage` pointing at the
next page. Each test registers its own members through `/auth/register` and its
own posts through `POST /posts`, then reads the explore timeline back.
"""

from uuid import uuid4

from fastapi.testclient import TestClient

from tests.helpers import strong_password


def _register(
    client: TestClient, *, email: str, username: str, display_name: str, bio: str, password: str
) -> dict:
    """Registers a member through the public endpoint this contract gives for it."""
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


def _follow(client: TestClient, *, token: str, target_id: str) -> None:
    response = client.post(f"/users/{target_id}/follow", headers=_auth(token))
    assert response.status_code == 201, response.text


def test_tc068_deleted_post_is_removed_from_the_explore_timeline(client: TestClient) -> None:
    diego_pw = strong_password()
    _register(
        client,
        email="diego@example.com",
        username="diego01",
        display_name="Diego",
        bio="Reader and distributed systems enthusiast.",
        password=diego_pw,
    )
    diego_tok = _login(client, email="diego@example.com", password=diego_pw)

    post = _create_post(client, token=diego_tok, text="Post to verify explore removal")
    post_id = post["id"]

    before = client.get("/feed/explore", params={"page": 1})
    assert before.status_code == 200, before.text
    assert post_id in {item["id"] for item in before.json()["items"]}

    deleted = client.delete(f"/posts/{post_id}", headers=_auth(diego_tok))
    assert deleted.status_code == 204, deleted.text

    after = client.get("/feed/explore", params={"page": 1})
    assert after.status_code == 200, after.text
    assert post_id not in {item["id"] for item in after.json()["items"]}


def test_tc102_explore_returns_recent_posts_newest_first_regardless_of_follow(
    client: TestClient,
) -> None:
    author_a_pw = strong_password()
    author_a = _register(
        client,
        email="synth.authora@example.com",
        username="synth_author_a",
        display_name="Synth Author A",
        bio="Posts in the morning.",
        password=author_a_pw,
    )
    author_a_tok = author_a["token"]

    author_b_pw = strong_password()
    author_b = _register(
        client,
        email="synth.authorb@example.com",
        username="synth_author_b",
        display_name="Synth Author B",
        bio="Posts in the afternoon.",
        password=author_b_pw,
    )
    author_b_tok = author_b["token"]

    explorer_pw = strong_password()
    explorer = _register(
        client,
        email="synth.explorerv@example.com",
        username="synth_explorer_v",
        display_name="Synth Explorer V",
        bio="Follows some, explores all.",
        password=explorer_pw,
    )
    explorer_tok = explorer["token"]

    _follow(client, token=explorer_tok, target_id=author_a["user"]["id"])

    post_ea1 = _create_post(client, token=author_a_tok, text="Morning update from A")
    post_eb1 = _create_post(client, token=author_b_tok, text="Afternoon update from B")

    feed = client.get("/feed/explore", params={"page": 1}, headers=_auth(explorer_tok))

    assert feed.status_code == 200, feed.text
    ids = [item["id"] for item in feed.json()["items"]]
    assert post_eb1["id"] in ids
    assert post_ea1["id"] in ids
    assert ids.index(post_eb1["id"]) < ids.index(post_ea1["id"])


def test_tc104_explore_endpoint_works_with_no_authorization_header(client: TestClient) -> None:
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

    _create_post(client, token=maria_tok, text="post-301 content")
    _create_post(client, token=maria_tok, text="post-302 content")

    assert "Authorization" not in client.headers

    response = client.get("/feed/explore", params={"page": 1})

    assert response.status_code == 200, response.text
    assert isinstance(response.json()["items"], list)


def _bulk_poster_setup(client: TestClient) -> list[str]:
    """Registers bulk_poster and publishes 25 posts; returns the post ids in
    creation order (post-b01 .. post-b25)."""
    poster_pw = strong_password()
    poster = _register(
        client,
        email="bulk.poster@example.com",
        username="bulk_poster",
        display_name="Bulk Poster",
        bio="Posts a lot.",
        password=poster_pw,
    )
    poster_tok = poster["token"]

    return [
        _create_post(client, token=poster_tok, text=f"post-b{i:02d} content")["id"]
        for i in range(1, 26)
    ]


def test_tc106_explore_timeline_paginates_at_20_posts_per_page(client: TestClient) -> None:
    post_ids = _bulk_poster_setup(client)

    first = client.get("/feed/explore", params={"page": 1})

    assert first.status_code == 200, first.text
    first_body = first.json()
    assert len(first_body["items"]) == 20
    expected_first_page = list(reversed(post_ids))[:20]
    assert [item["id"] for item in first_body["items"]] == expected_first_page
    assert first_body["nextPage"] == 2

    second = client.get("/feed/explore", params={"page": 2})

    assert second.status_code == 200, second.text
    second_body = second.json()
    assert len(second_body["items"]) == 5
    expected_second_page = list(reversed(post_ids))[20:25]
    assert [item["id"] for item in second_body["items"]] == expected_second_page
    assert second_body["nextPage"] is None
