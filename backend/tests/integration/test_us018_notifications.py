"""US-018: in-app notifications for follows, likes and replies (AC-042, AC-043, AC-044).

GET /notifications lists the caller's notifications (newest first) with the current
unread count. POST /notifications/read marks the given notification ids as read and
returns the caller's updated unread count.
"""

from uuid import uuid4

from fastapi.testclient import TestClient

from tests.helpers import strong_password


def _register(
    client: TestClient, *, email: str, username: str, display_name: str, bio: str, password: str
) -> dict:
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


def _auth(token: str) -> dict:
    return {"Authorization": f"Bearer {token}"}


def test_tc144_follow_action_creates_a_notification_for_the_followed_member(
    client: TestClient,
) -> None:
    suffix = uuid4().hex[:8]
    a = _register(
        client,
        email=f"synth.notifa-{suffix}@example.com",
        username=f"synth_notif_a_{suffix}",
        display_name="Synth Notif A",
        bio="Test follower account.",
        password=strong_password(),
    )
    b = _register(
        client,
        email=f"synth.notifb-{suffix}@example.com",
        username=f"synth_notif_b_{suffix}",
        display_name="Synth Notif B",
        bio="Test followee account.",
        password=strong_password(),
    )
    a_tok = a["token"]
    b_id = b["user"]["id"]
    b_tok = b["token"]

    follow = client.post(f"/users/{b_id}/follow", headers=_auth(a_tok))
    assert follow.status_code == 201, follow.text

    notifications = client.get("/notifications", params={"page": 1}, headers=_auth(b_tok))
    assert notifications.status_code == 200, notifications.text
    body = notifications.json()
    assert body["unreadCount"] >= 1

    match = next(
        (
            item
            for item in body["items"]
            if item["type"] == "follow" and item["actorUsername"] == a["user"]["username"]
        ),
        None,
    )
    assert match is not None, body["items"]
    assert match["postId"] is None


def test_tc146_liking_a_post_creates_a_notification_identifying_the_liker_action_and_post(
    client: TestClient,
) -> None:
    suffix = uuid4().hex[:8]
    e = _register(
        client,
        email=f"synth.notife-{suffix}@example.com",
        username=f"synth_notif_e_{suffix}",
        display_name="Synth Notif E",
        bio="Test post owner.",
        password=strong_password(),
    )
    f = _register(
        client,
        email=f"synth.notiff-{suffix}@example.com",
        username=f"synth_notif_f_{suffix}",
        display_name="Synth Notif F",
        bio="Test liker.",
        password=strong_password(),
    )
    e_tok = e["token"]
    f_tok = f["token"]

    post = client.post(
        "/posts", json={"text": "Testing notifications for likes."}, headers=_auth(e_tok)
    )
    assert post.status_code == 201, post.text
    post_id = post.json()["id"]

    like = client.post(f"/posts/{post_id}/like", headers=_auth(f_tok))
    assert like.status_code == 201, like.text

    notifications = client.get("/notifications", params={"page": 1}, headers=_auth(e_tok))
    assert notifications.status_code == 200, notifications.text
    body = notifications.json()
    assert body["unreadCount"] >= 1

    match = next(
        (
            item
            for item in body["items"]
            if item["type"] == "like"
            and item["actorUsername"] == f["user"]["username"]
            and item["postId"] == post_id
        ),
        None,
    )
    assert match is not None, body["items"]


def test_tc147_replying_to_a_post_creates_a_notification_identifying_the_replier_action_and_post(
    client: TestClient,
) -> None:
    suffix = uuid4().hex[:8]
    g = _register(
        client,
        email=f"synth.notifg-{suffix}@example.com",
        username=f"synth_notif_g_{suffix}",
        display_name="Synth Notif G",
        bio="Test post owner.",
        password=strong_password(),
    )
    h = _register(
        client,
        email=f"synth.notifh-{suffix}@example.com",
        username=f"synth_notif_h_{suffix}",
        display_name="Synth Notif H",
        bio="Test replier.",
        password=strong_password(),
    )
    g_tok = g["token"]
    h_tok = h["token"]

    post = client.post(
        "/posts", json={"text": "Testing notifications for replies."}, headers=_auth(g_tok)
    )
    assert post.status_code == 201, post.text
    post_id = post.json()["id"]

    reply = client.post(
        f"/posts/{post_id}/replies",
        json={"text": "Great post, thanks for sharing!"},
        headers=_auth(h_tok),
    )
    assert reply.status_code == 201, reply.text

    notifications = client.get("/notifications", params={"page": 1}, headers=_auth(g_tok))
    assert notifications.status_code == 200, notifications.text
    body = notifications.json()
    assert body["unreadCount"] >= 1

    match = next(
        (
            item
            for item in body["items"]
            if item["type"] == "reply"
            and item["actorUsername"] == h["user"]["username"]
            and item["postId"] == post_id
        ),
        None,
    )
    assert match is not None, body["items"]


def test_tc150_marking_all_notifications_as_read_updates_the_unread_count_to_zero(
    client: TestClient,
) -> None:
    suffix = uuid4().hex[:8]
    m = _register(
        client,
        email=f"synth.notifm-{suffix}@example.com",
        username=f"synth_notif_m_{suffix}",
        display_name="Synth Notif M",
        bio="Test receiver.",
        password=strong_password(),
    )
    n = _register(
        client,
        email=f"synth.notifn-{suffix}@example.com",
        username=f"synth_notif_n_{suffix}",
        display_name="Synth Notif N",
        bio="Test follower.",
        password=strong_password(),
    )
    m_tok = m["token"]
    n_tok = n["token"]
    m_id = m["user"]["id"]

    follow = client.post(f"/users/{m_id}/follow", headers=_auth(n_tok))
    assert follow.status_code == 201, follow.text

    before = client.get("/notifications", params={"page": 1}, headers=_auth(m_tok))
    assert before.status_code == 200, before.text
    before_body = before.json()
    assert before_body["unreadCount"] == 1
    notif_id = before_body["items"][0]["id"]

    mark_read = client.post("/notifications/read", json={"ids": [notif_id]}, headers=_auth(m_tok))
    assert mark_read.status_code == 200, mark_read.text
    assert mark_read.json()["unreadCount"] == 0

    after = client.get("/notifications", params={"page": 1}, headers=_auth(m_tok))
    assert after.status_code == 200, after.text
    after_body = after.json()
    assert after_body["unreadCount"] == 0
    match = next((item for item in after_body["items"] if item["id"] == notif_id), None)
    assert match is not None, after_body["items"]
    assert match["isRead"] is True


def test_tc151_marking_one_notification_as_read_leaves_other_notifications_unread(
    client: TestClient,
) -> None:
    suffix = uuid4().hex[:8]
    o = _register(
        client,
        email=f"synth.notifo-{suffix}@example.com",
        username=f"synth_notif_o_{suffix}",
        display_name="Synth Notif O",
        bio="Test receiver.",
        password=strong_password(),
    )
    p = _register(
        client,
        email=f"synth.notifp-{suffix}@example.com",
        username=f"synth_notif_p_{suffix}",
        display_name="Synth Notif P",
        bio="Test follower one.",
        password=strong_password(),
    )
    q = _register(
        client,
        email=f"synth.notifq-{suffix}@example.com",
        username=f"synth_notif_q_{suffix}",
        display_name="Synth Notif Q",
        bio="Test follower two.",
        password=strong_password(),
    )
    o_tok = o["token"]
    p_tok = p["token"]
    q_tok = q["token"]
    o_id = o["user"]["id"]

    follow_p = client.post(f"/users/{o_id}/follow", headers=_auth(p_tok))
    assert follow_p.status_code == 201, follow_p.text
    follow_q = client.post(f"/users/{o_id}/follow", headers=_auth(q_tok))
    assert follow_q.status_code == 201, follow_q.text

    before = client.get("/notifications", params={"page": 1}, headers=_auth(o_tok))
    assert before.status_code == 200, before.text
    before_body = before.json()
    assert before_body["unreadCount"] == 2

    p_notification = next(
        item for item in before_body["items"] if item["actorUsername"] == p["user"]["username"]
    )
    q_notification = next(
        item for item in before_body["items"] if item["actorUsername"] == q["user"]["username"]
    )

    mark_read = client.post(
        "/notifications/read", json={"ids": [p_notification["id"]]}, headers=_auth(o_tok)
    )
    assert mark_read.status_code == 200, mark_read.text
    assert mark_read.json()["unreadCount"] == 1

    after = client.get("/notifications", params={"page": 1}, headers=_auth(o_tok))
    assert after.status_code == 200, after.text
    after_body = after.json()
    assert after_body["unreadCount"] == 1

    after_p = next(item for item in after_body["items"] if item["id"] == p_notification["id"])
    after_q = next(item for item in after_body["items"] if item["id"] == q_notification["id"])
    assert after_p["isRead"] is True
    assert after_q["isRead"] is False


def test_tc153_viewing_notifications_without_signing_in_is_rejected(
    client: TestClient,
) -> None:
    assert "Authorization" not in client.headers

    response = client.get("/notifications", params={"page": 1})

    assert response.status_code == 401, response.text


def test_tc154_marking_notifications_as_read_without_signing_in_is_rejected(
    client: TestClient,
) -> None:
    assert "Authorization" not in client.headers

    response = client.post("/notifications/read", json={"ids": []})

    assert response.status_code == 401, response.text
