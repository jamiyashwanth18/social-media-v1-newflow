"""US-013: view my follow-based home feed (AC-029, AC-030, AC-031).

GET /feed/home returns the signed-in caller's posts from the members they follow,
newest first, 20 per page, with an empty `items` list when the caller follows
nobody or those they follow have not posted. Each test registers its own members
through `/auth/register` (the contract's only way to create an account) and its
own posts through `POST /posts`, then reads the feed back.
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


def test_tc069_deleted_post_is_removed_from_a_followers_home_feed(client: TestClient) -> None:
    diego_pw = strong_password()
    diego = _register(
        client,
        email="diego@example.com",
        username="diego01",
        display_name="Diego",
        bio="Reader and distributed systems enthusiast.",
        password=diego_pw,
    )
    diego_tok = _login(client, email="diego@example.com", password=diego_pw)

    mia_pw = strong_password()
    mia = _register(
        client,
        email="mia.chen@example.com",
        username="mia_chen",
        display_name="Mia Chen",
        bio="Explorer of ideas.",
        password=mia_pw,
    )
    mia_tok = mia["token"]

    _follow(client, token=mia_tok, target_id=diego["user"]["id"])

    post = _create_post(client, token=diego_tok, text="Post to verify home feed removal")
    post_id = post["id"]

    before = client.get("/feed/home", params={"page": 1}, headers=_auth(mia_tok))
    assert before.status_code == 200, before.text
    assert post_id in {item["id"] for item in before.json()["items"]}

    deleted = client.delete(f"/posts/{post_id}", headers=_auth(diego_tok))
    assert deleted.status_code == 204, deleted.text

    after = client.get("/feed/home", params={"page": 1}, headers=_auth(mia_tok))
    assert after.status_code == 200, after.text
    assert post_id not in {item["id"] for item in after.json()["items"]}


def test_tc028_unfollow_decreases_follower_count_and_removes_posts_from_home_feed(
    client: TestClient,
) -> None:
    maria_pw = strong_password()
    maria = _register(
        client,
        email=f"maria-{uuid4().hex[:8]}@example.com",
        username="maria_dev",
        display_name="Maria Dev",
        bio="Backend engineer and coffee enthusiast, building APIs by day.",
        password=maria_pw,
    )
    maria_id = maria["user"]["id"]
    maria_tok = maria["token"]

    jon_pw = strong_password()
    jon = _register(
        client,
        email=f"jon-{uuid4().hex[:8]}@example.com",
        username="jon_wu",
        display_name="Jon Wu",
        bio="Member of the community.",
        password=jon_pw,
    )
    jon_tok = jon["token"]

    _follow(client, token=jon_tok, target_id=maria_id)

    post_301 = _create_post(client, token=maria_tok, text="Hello world, excited to join!")
    post_302 = _create_post(client, token=maria_tok, text="Just shipped a new feature.")

    followed = client.get("/users/maria_dev")
    assert followed.status_code == 200, followed.text
    followers_after_follow = followed.json()["followersCount"]

    unfollow = client.delete(f"/users/{maria_id}/follow", headers=_auth(jon_tok))
    assert unfollow.status_code == 204, unfollow.text
    assert unfollow.text == "" or unfollow.content == b""

    profile = client.get("/users/maria_dev")
    assert profile.status_code == 200, profile.text
    assert profile.json()["followersCount"] == followers_after_follow - 1

    feed = client.get("/feed/home", params={"page": 1}, headers=_auth(jon_tok))
    assert feed.status_code == 200, feed.text
    ids = {item["id"] for item in feed.json()["items"]}
    assert post_301["id"] not in ids
    assert post_302["id"] not in ids


def test_tc058_feed_shows_followed_members_posts_newest_first(client: TestClient) -> None:
    maria_pw = strong_password()
    maria = _register(
        client,
        email="maria.dev@example.com",
        username="maria_dev",
        display_name="Maria Dev",
        bio="Backend engineer and coffee enthusiast, building APIs by day.",
        password=maria_pw,
    )
    maria_id = maria["user"]["id"]
    maria_tok = maria["token"]

    jon_pw = strong_password()
    jon = _register(
        client,
        email="jon.wu@example.com",
        username="jon_wu",
        display_name="Jon Wu",
        bio="Member of the community.",
        password=jon_pw,
    )
    jon_tok = jon["token"]

    _follow(client, token=jon_tok, target_id=maria_id)

    post_301 = _create_post(client, token=maria_tok, text="Hello world, excited to join!")
    post_302 = _create_post(client, token=maria_tok, text="Just shipped a new feature.")

    feed = client.get("/feed/home", params={"page": 1}, headers=_auth(jon_tok))

    assert feed.status_code == 200, feed.text
    body = feed.json()
    ids = [item["id"] for item in body["items"]]
    assert ids == [post_302["id"], post_301["id"]]
    assert body["nextPage"] is None


def test_tc060_home_feed_rejects_a_request_with_no_session(client: TestClient) -> None:
    assert "Authorization" not in client.headers

    response = client.get("/feed/home", params={"page": 1})

    assert response.status_code == 401, response.text


def test_tc061_home_feed_is_empty_when_following_nobody(client: TestClient) -> None:
    pw = strong_password()
    _register(
        client,
        email="synth.feed01@example.com",
        username="synth_feed01",
        display_name="Synth Feed One",
        bio="Follows nobody.",
        password=pw,
    )
    tok = _login(client, email="synth.feed01@example.com", password=pw)

    feed = client.get("/feed/home", params={"page": 1}, headers=_auth(tok))

    assert feed.status_code == 200, feed.text
    body = feed.json()
    assert body["items"] == []
    assert body["nextPage"] is None


def test_tc062_home_feed_is_empty_when_followed_members_have_no_posts(client: TestClient) -> None:
    author_pw = strong_password()
    author = _register(
        client,
        email="synth.author00@example.com",
        username="synth_author00",
        display_name="Synth Author Zero",
        bio="Has never posted.",
        password=author_pw,
    )
    author_id = author["user"]["id"]

    viewer_pw = strong_password()
    viewer = _register(
        client,
        email="synth.feed02@example.com",
        username="synth_feed02",
        display_name="Synth Feed Two",
        bio="Follows someone quiet.",
        password=viewer_pw,
    )
    viewer_tok = viewer["token"]

    _follow(client, token=viewer_tok, target_id=author_id)

    tok = _login(client, email="synth.feed02@example.com", password=viewer_pw)
    feed = client.get("/feed/home", params={"page": 1}, headers=_auth(tok))

    assert feed.status_code == 200, feed.text
    body = feed.json()
    assert body["items"] == []
    assert body["nextPage"] is None


def _bulk_poster_setup(client: TestClient) -> tuple[str, list[str]]:
    """Registers synth_feed03, bulk_poster, 25 posts and the follow; returns the
    viewer's token and the 25 post ids in creation order (post-b01 .. post-b25)."""
    poster_pw = strong_password()
    poster = _register(
        client,
        email="bulk.poster@example.com",
        username="bulk_poster",
        display_name="Bulk Poster",
        bio="Posts a lot.",
        password=poster_pw,
    )
    poster_id = poster["user"]["id"]
    poster_tok = poster["token"]

    viewer_pw = strong_password()
    viewer = _register(
        client,
        email="synth.feed03@example.com",
        username="synth_feed03",
        display_name="Synth Feed Three",
        bio="Follows a prolific poster.",
        password=viewer_pw,
    )
    viewer_tok = viewer["token"]

    _follow(client, token=viewer_tok, target_id=poster_id)

    post_ids = [
        _create_post(client, token=poster_tok, text=f"post-b{i:02d} content")["id"]
        for i in range(1, 26)
    ]

    tok = _login(client, email="synth.feed03@example.com", password=viewer_pw)
    return tok, post_ids


def test_tc064_first_page_of_home_feed_shows_20_posts_with_a_next_page(client: TestClient) -> None:
    tok, post_ids = _bulk_poster_setup(client)

    feed = client.get("/feed/home", params={"page": 1}, headers=_auth(tok))

    assert feed.status_code == 200, feed.text
    body = feed.json()
    assert len(body["items"]) == 20
    expected_ids = list(reversed(post_ids))[:20]
    assert [item["id"] for item in body["items"]] == expected_ids
    assert body["nextPage"] == 2


def test_tc065_second_page_of_home_feed_shows_the_remaining_posts(client: TestClient) -> None:
    tok, post_ids = _bulk_poster_setup(client)

    feed = client.get("/feed/home", params={"page": 2}, headers=_auth(tok))

    assert feed.status_code == 200, feed.text
    body = feed.json()
    assert len(body["items"]) == 5
    expected_ids = list(reversed(post_ids))[20:25]
    assert [item["id"] for item in body["items"]] == expected_ids
    assert body["nextPage"] is None
