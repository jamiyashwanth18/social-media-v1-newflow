"""US-007: publish a short plain-text post. US-008: edit one's own post text. US-009:
delete your own post (backend/app/routers/posts.py)."""

from datetime import UTC, datetime
from uuid import uuid4

import pytest
from fastapi import HTTPException
from pydantic import ValidationError
from sqlalchemy.orm import Session

from app.auth import USER_ROLE, hash_password
from app.models import Like, Post, User
from app.routers.posts import (
    create_post,
    create_reply,
    delete_post,
    get_post,
    like_post,
    report_post,
    unlike_post,
    update_post,
)
from app.schemas import PostCreateRequest, PostUpdateRequest


def _make_user(db_session: Session, **overrides: object) -> User:
    values: dict[str, object] = {
        "id": str(uuid4()),
        "email": f"{uuid4().hex[:8]}@example.com",
        "username": f"user_{uuid4().hex[:8]}",
        "display_name": "Diego Dev",
        "bio": "Reads books about distributed systems.",
        "password_hash": hash_password("Str0ngP@ssw0rd!"),
        "role": USER_ROLE,
    }
    values.update(overrides)
    user = User(**values)
    db_session.add(user)
    db_session.flush()
    return user


def test_ac017_publishes_the_post_with_its_text_and_creation_time(db_session: Session) -> None:
    user = _make_user(db_session)
    body = PostCreateRequest(text="Just finished reading a great book on distributed systems!")

    response = create_post(body, user, db_session)

    assert response.id
    assert response.text == "Just finished reading a great book on distributed systems!"
    assert response.published_at is not None

    stored = db_session.get(Post, response.id)
    assert stored is not None
    assert stored.author_id == user.id
    assert stored.content == "Just finished reading a great book on distributed systems!"


def test_ac017_accepts_exactly_500_characters(db_session: Session) -> None:
    user = _make_user(db_session)
    text = "x" * 500
    body = PostCreateRequest(text=text)

    response = create_post(body, user, db_session)

    assert response.text == text
    assert len(response.text) == 500


def test_ac018_rejects_text_over_500_characters() -> None:
    with pytest.raises(ValidationError):
        PostCreateRequest(text="x" * 501)


def test_ac019_rejects_an_empty_post() -> None:
    with pytest.raises(ValidationError):
        PostCreateRequest(text="")


def _make_post(db_session: Session, author: User, **overrides: object) -> Post:
    values: dict[str, object] = {
        "id": str(uuid4()),
        "author_id": author.id,
        "content": "A post to delete",
        "is_edited": False,
        "created_at": datetime.now(UTC),
    }
    values.update(overrides)
    post = Post(**values)
    db_session.add(post)
    db_session.flush()
    return post


def test_ac022_owner_deletes_their_own_post(db_session: Session) -> None:
    owner = _make_user(db_session)
    post = _make_post(db_session, owner)

    result = delete_post(post.id, owner, db_session)

    assert result is None
    stored = db_session.get(Post, post.id)
    assert stored.removed_at is not None


def test_ac022_deleted_post_is_no_longer_found(db_session: Session) -> None:
    owner = _make_user(db_session)
    post = _make_post(db_session, owner)

    delete_post(post.id, owner, db_session)

    with pytest.raises(HTTPException) as exc_info:
        get_post(post.id, db_session)
    assert exc_info.value.status_code == 404


def test_ac022_deleting_an_already_deleted_post_is_refused(db_session: Session) -> None:
    owner = _make_user(db_session)
    post = _make_post(db_session, owner)
    delete_post(post.id, owner, db_session)

    with pytest.raises(HTTPException) as exc_info:
        delete_post(post.id, owner, db_session)
    assert exc_info.value.status_code == 404


def test_ac022_deleting_an_unknown_post_is_refused(db_session: Session) -> None:
    owner = _make_user(db_session)

    with pytest.raises(HTTPException) as exc_info:
        delete_post(str(uuid4()), owner, db_session)
    assert exc_info.value.status_code == 404


def test_ac023_rejects_deleting_another_members_post(db_session: Session) -> None:
    owner = _make_user(db_session)
    other = _make_user(db_session)
    post = _make_post(db_session, owner)

    with pytest.raises(HTTPException) as exc_info:
        delete_post(post.id, other, db_session)
    assert exc_info.value.status_code == 403
    stored = db_session.get(Post, post.id)
    assert stored.removed_at is None


def test_ac020_edits_the_text_and_marks_the_post_as_edited(db_session: Session) -> None:
    owner = _make_user(db_session)
    post = _make_post(db_session, owner, content="Original launch announcement for my app")
    body = PostUpdateRequest(text="Updated launch announcement, now live!")

    response = update_post(post.id, body, owner, db_session)

    assert response.text == "Updated launch announcement, now live!"
    assert response.is_edited is True

    stored = db_session.get(Post, post.id)
    assert stored is not None
    assert stored.content == "Updated launch announcement, now live!"
    assert stored.is_edited is True


def test_ac021_rejects_editing_another_members_post(db_session: Session) -> None:
    owner = _make_user(db_session)
    other = _make_user(db_session)
    post = _make_post(db_session, owner, content="Original launch announcement for my app")
    body = PostUpdateRequest(text="Trying to change someone else's post")

    with pytest.raises(HTTPException) as exc:
        update_post(post.id, body, other, db_session)

    assert exc.value.status_code == 403
    stored = db_session.get(Post, post.id)
    assert stored is not None
    assert stored.content == "Original launch announcement for my app"
    assert stored.is_edited is False


def test_ac020_edit_fails_for_an_unknown_post_id(db_session: Session) -> None:
    owner = _make_user(db_session)
    body = PostUpdateRequest(text="Updated text")

    with pytest.raises(HTTPException) as exc:
        update_post(str(uuid4()), body, owner, db_session)

    assert exc.value.status_code == 404


def test_ac020_rejects_text_over_the_character_limit() -> None:
    with pytest.raises(ValidationError):
        PostUpdateRequest(text="x" * 501)


def test_ac035_likes_an_unliked_post_and_marks_it_liked(db_session: Session) -> None:
    from fastapi import Response

    owner = _make_user(db_session)
    liker = _make_user(db_session)
    post = _make_post(db_session, owner)
    response = Response()

    result = like_post(post.id, liker, db_session, response)

    assert result.like_count == 1
    assert result.liked_by_viewer is True
    stored = db_session.query(Like).filter_by(post_id=post.id, user_id=liker.id).one_or_none()
    assert stored is not None


def test_ac035_liking_an_unknown_post_is_refused(db_session: Session) -> None:
    from fastapi import Response

    liker = _make_user(db_session)

    with pytest.raises(HTTPException) as exc_info:
        like_post(str(uuid4()), liker, db_session, Response())
    assert exc_info.value.status_code == 404


def test_ac037_liking_the_same_post_twice_counts_once(db_session: Session) -> None:
    from fastapi import Response

    owner = _make_user(db_session)
    liker = _make_user(db_session)
    post = _make_post(db_session, owner)

    first = like_post(post.id, liker, db_session, Response())
    second_response = Response()
    second = like_post(post.id, liker, db_session, second_response)

    assert first.like_count == 1
    assert second.like_count == 1
    assert second_response.status_code == 200
    count = db_session.query(Like).filter_by(post_id=post.id, user_id=liker.id).count()
    assert count == 1


def test_ac036_unlikes_a_liked_post_and_unmarks_it(db_session: Session) -> None:
    from fastapi import Response

    owner = _make_user(db_session)
    liker = _make_user(db_session)
    post = _make_post(db_session, owner)
    like_post(post.id, liker, db_session, Response())

    result = unlike_post(post.id, liker, db_session)

    assert result.like_count == 0
    assert result.liked_by_viewer is False
    stored = db_session.query(Like).filter_by(post_id=post.id, user_id=liker.id).one_or_none()
    assert stored is None


def test_ac036_unliking_a_post_never_liked_leaves_count_unchanged(db_session: Session) -> None:
    owner = _make_user(db_session)
    liker = _make_user(db_session)
    post = _make_post(db_session, owner)

    result = unlike_post(post.id, liker, db_session)

    assert result.like_count == 0
    assert result.liked_by_viewer is False


def test_ac036_unliking_an_unknown_post_is_refused(db_session: Session) -> None:
    liker = _make_user(db_session)

    with pytest.raises(HTTPException) as exc_info:
        unlike_post(str(uuid4()), liker, db_session)
    assert exc_info.value.status_code == 404


def test_ac035_get_post_shows_like_count_and_liked_by_viewer(db_session: Session) -> None:
    from fastapi import Response

    owner = _make_user(db_session)
    liker = _make_user(db_session)
    post = _make_post(db_session, owner)
    like_post(post.id, liker, db_session, Response())

    liked_view = get_post(post.id, db_session, liker)
    anon_view = get_post(post.id, db_session, None)

    assert liked_view.like_count == 1
    assert liked_view.liked_by_viewer is True
    assert anon_view.like_count == 1
    assert anon_view.liked_by_viewer is False


def test_ac024_reads_a_post_without_signing_in(db_session: Session) -> None:
    owner = _make_user(db_session, username="maria_dev")
    post = _make_post(db_session, owner, content="Hello world, excited to join!")

    response = get_post(post.id, db_session, None)

    assert response.text == "Hello world, excited to join!"
    assert response.like_count == 0
    assert response.liked_by_viewer is False


def test_ac024_post_lookup_needs_no_sign_in() -> None:
    import inspect

    assert "current_user" not in inspect.signature(get_post).parameters


def test_ac025_liking_a_post_requires_sign_in() -> None:
    import inspect

    assert "current_user" in str(inspect.signature(like_post).parameters["user"])


def test_ac025_replying_to_a_post_requires_sign_in() -> None:
    import inspect

    assert "current_user" in str(inspect.signature(create_reply).parameters["user"])


def test_ac025_reporting_a_post_requires_sign_in() -> None:
    import inspect

    assert "current_user" in str(inspect.signature(report_post).parameters["user"])
