"""US-007: publish a short plain-text post (AC-017, AC-018, AC-019).
US-008: edit the text of one's own post (AC-020, AC-021, NFR-006).
US-009: delete one's own post (AC-022, AC-023, NFR-006).

A signed-in member submits plain text up to ~500 characters; an empty or over-limit
body is rejected by the request model itself (`PostCreateRequest`/`PostUpdateRequest`),
before any handler code runs.
"""

from datetime import UTC, datetime
from typing import Annotated
from uuid import uuid4

from fastapi import APIRouter, Depends, Path, Query, Response
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.auth import current_user, current_user_optional
from app.database import get_db
from app.errors import NOT_POST_OWNER, NOT_SIGNED_IN, POST_NOT_FOUND
from app.models import Like, Post, Reply, Report, User
from app.routers.notifications import create_notification
from app.schemas import (
    LikeResponse,
    PostCreateRequest,
    PostDetailResponse,
    PostSummary,
    PostUpdateRequest,
    PostUpdateResponse,
    RepliesResponse,
    ReplyCreateRequest,
    ReplyResponse,
    ReportCreateRequest,
    ReportResponse,
)

router = APIRouter(prefix="/posts", tags=["Posts"])

# No AC fixes a page size for replies; this is an internal choice, not part of the
# contract (same choice as the home feed, app/routers/feed.py).
REPLIES_PAGE_SIZE = 20


@router.post(
    "",
    status_code=201,
    responses={NOT_SIGNED_IN.status_code: {"description": NOT_SIGNED_IN.detail}},
)
def create_post(
    body: PostCreateRequest,
    user: Annotated[User, Depends(current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> PostSummary:
    """AC-017: publish the post and return it with its creation time. Required-field and
    character-limit validation (AC-018, AC-019) is the request model itself
    (`PostCreateRequest`, app/schemas.py).
    """
    now = datetime.now(UTC)
    post = Post(id=str(uuid4()), author_id=user.id, content=body.text, created_at=now)
    db.add(post)
    db.commit()
    return PostSummary(id=post.id, text=post.content, published_at=post.created_at)


def _find_post(db: Session, post_id: str) -> Post:
    """AC-022: a removed post is treated as gone, not merely as its own row."""
    post = db.get(Post, post_id)
    if post is None or post.removed_at is not None:
        raise POST_NOT_FOUND
    return post


def _like_count(db: Session, post_id: str) -> int:
    return db.scalar(select(func.count()).select_from(Like).where(Like.post_id == post_id)) or 0


def _find_like(db: Session, post_id: str, user_id: str) -> Like | None:
    return db.scalars(select(Like).where(Like.post_id == post_id, Like.user_id == user_id)).first()


def _has_liked(db: Session, post_id: str, user_id: str) -> bool:
    return _find_like(db, post_id, user_id) is not None


@router.get(
    "/{post_id}",
    responses={POST_NOT_FOUND.status_code: {"description": POST_NOT_FOUND.detail}},
)
def get_post(
    post_id: Annotated[str, Path()],
    db: Annotated[Session, Depends(get_db)],
    viewer: Annotated[User | None, Depends(current_user_optional)] = None,
) -> PostDetailResponse:
    """US-010: a public post, with its like count and whether the caller liked it. Public:
    no sign-in required. AC-022: a deleted post is reported as not found. AC-035/AC-036:
    `like_count` is the number of members who currently like the post, and
    `liked_by_viewer` is `true` only when the signed-in caller is one of them (always
    `false` for a signed-out caller). `is_edited` reflects AC-020.
    """
    post = _find_post(db, post_id)
    return PostDetailResponse(
        id=post.id,
        text=post.content,
        published_at=post.created_at,
        like_count=_like_count(db, post.id),
        liked_by_viewer=viewer is not None and _has_liked(db, post.id, viewer.id),
        is_edited=post.is_edited,
    )


@router.patch(
    "/{post_id}",
    responses={
        NOT_SIGNED_IN.status_code: {"description": NOT_SIGNED_IN.detail},
        NOT_POST_OWNER.status_code: {"description": NOT_POST_OWNER.detail},
        POST_NOT_FOUND.status_code: {"description": POST_NOT_FOUND.detail},
    },
)
def update_post(
    post_id: Annotated[str, Path()],
    body: PostUpdateRequest,
    user: Annotated[User, Depends(current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> PostUpdateResponse:
    """AC-020: edit the text of a post the caller owns and mark it as edited. AC-021 /
    NFR-006: refused when the caller did not create the post. Required-field and
    character-limit validation is the request model itself (`PostUpdateRequest`).
    """
    post = _find_post(db, post_id)
    if post.author_id != user.id:
        raise NOT_POST_OWNER
    post.content = body.text
    post.is_edited = True
    post.updated_at = datetime.now(UTC)
    db.commit()
    return PostUpdateResponse(
        id=post.id,
        text=post.content,
        published_at=post.created_at,
        is_edited=post.is_edited,
    )


@router.delete(
    "/{post_id}",
    status_code=204,
    responses={
        NOT_SIGNED_IN.status_code: {"description": NOT_SIGNED_IN.detail},
        NOT_POST_OWNER.status_code: {"description": NOT_POST_OWNER.detail},
        POST_NOT_FOUND.status_code: {"description": POST_NOT_FOUND.detail},
    },
)
def delete_post(
    post_id: Annotated[str, Path()],
    user: Annotated[User, Depends(current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> None:
    """AC-022: the owner deletes their own post, removing it from their profile, feeds
    and the explore timeline. AC-023: a signed-in member who does not own the post is
    refused.
    """
    post = _find_post(db, post_id)
    if post.author_id != user.id:
        raise NOT_POST_OWNER
    post.removed_at = datetime.now(UTC)
    db.commit()
    return None


@router.post(
    "/{post_id}/like",
    status_code=201,
    responses={
        NOT_SIGNED_IN.status_code: {"description": NOT_SIGNED_IN.detail},
        POST_NOT_FOUND.status_code: {"description": POST_NOT_FOUND.detail},
    },
)
def like_post(
    post_id: Annotated[str, Path()],
    user: Annotated[User, Depends(current_user)],
    db: Annotated[Session, Depends(get_db)],
    response: Response,
) -> LikeResponse:
    """AC-035: like a post, increasing its like count and marking it as liked by the
    caller. AC-037: idempotent per user; liking the same post twice only counts once,
    returning 200 (rather than 201) the second time, since nothing new was created.
    """
    post = _find_post(db, post_id)
    if _find_like(db, post.id, user.id) is None:
        db.add(
            Like(id=str(uuid4()), post_id=post.id, user_id=user.id, created_at=datetime.now(UTC))
        )
        create_notification(
            db, recipient_id=post.author_id, actor_id=user.id, type="like", post_id=post.id
        )
        db.commit()
    else:
        response.status_code = 200
    return LikeResponse(like_count=_like_count(db, post.id), liked_by_viewer=True)


@router.delete(
    "/{post_id}/like",
    responses={
        NOT_SIGNED_IN.status_code: {"description": NOT_SIGNED_IN.detail},
        POST_NOT_FOUND.status_code: {"description": POST_NOT_FOUND.detail},
    },
)
def unlike_post(
    post_id: Annotated[str, Path()],
    user: Annotated[User, Depends(current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> LikeResponse:
    """AC-036: remove the caller's own like, decreasing the like count and no longer
    marking the post as liked by them. Removing a like never given leaves the count
    unchanged.
    """
    post = _find_post(db, post_id)
    like = _find_like(db, post.id, user.id)
    if like is not None:
        db.delete(like)
        db.commit()
    return LikeResponse(like_count=_like_count(db, post.id), liked_by_viewer=False)


@router.post(
    "/{post_id}/replies",
    status_code=201,
    responses={
        NOT_SIGNED_IN.status_code: {"description": NOT_SIGNED_IN.detail},
        POST_NOT_FOUND.status_code: {"description": POST_NOT_FOUND.detail},
    },
)
def create_reply(
    post_id: Annotated[str, Path()],
    body: ReplyCreateRequest,
    user: Annotated[User, Depends(current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> ReplyResponse:
    """AC-038: reply to a post with plain text within the character limit, and return
    the reply with the replier's username and its creation time. AC-039: an empty or
    over-limit reply is rejected (422) by `ReplyCreateRequest` itself, before this body
    runs.
    """
    post = _find_post(db, post_id)
    now = datetime.now(UTC)
    reply = Reply(
        id=str(uuid4()),
        post_id=post.id,
        author_id=user.id,
        content=body.text,
        created_at=now,
    )
    db.add(reply)
    create_notification(
        db, recipient_id=post.author_id, actor_id=user.id, type="reply", post_id=post.id
    )
    db.commit()
    return ReplyResponse(
        id=reply.id,
        text=reply.content,
        author_username=user.username or "",
        published_at=reply.created_at,
    )


@router.get(
    "/{post_id}/replies",
    responses={POST_NOT_FOUND.status_code: {"description": POST_NOT_FOUND.detail}},
)
def list_replies(
    post_id: Annotated[str, Path()],
    db: Annotated[Session, Depends(get_db)],
    page: Annotated[int, Query(ge=1)] = 1,
) -> RepliesResponse:
    """US-016, US-010: a post's replies, newest first, one page at a time. Public: no
    sign-in required.
    """
    post = _find_post(db, post_id)
    rows = db.execute(
        select(Reply, User)
        .join(User, User.id == Reply.author_id)
        .where(Reply.post_id == post.id)
        .order_by(Reply.created_at.desc(), Reply.id.desc())
        .offset((page - 1) * REPLIES_PAGE_SIZE)
        .limit(REPLIES_PAGE_SIZE + 1)
    ).all()
    has_more = len(rows) > REPLIES_PAGE_SIZE
    items = [
        ReplyResponse(
            id=reply.id,
            text=reply.content,
            author_username=author.username or "",
            published_at=reply.created_at,
        )
        for reply, author in rows[:REPLIES_PAGE_SIZE]
    ]
    return RepliesResponse(items=items, page=page, has_more=has_more)


@router.post(
    "/{post_id}/report",
    status_code=201,
    responses={
        NOT_SIGNED_IN.status_code: {"description": NOT_SIGNED_IN.detail},
        POST_NOT_FOUND.status_code: {"description": POST_NOT_FOUND.detail},
    },
)
def report_post(
    post_id: Annotated[str, Path()],
    body: ReportCreateRequest,
    user: Annotated[User, Depends(current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> ReportResponse:
    """AC-045: record a report of the post, with an optional reason, adding it to the
    moderation queue. AC-046: reporting the same post again does not duplicate it in the
    queue; the existing report is returned instead.
    """
    _find_post(db, post_id)
    existing = db.scalars(
        select(Report).where(Report.post_id == post_id, Report.reporter_id == user.id)
    ).first()
    if existing is not None:
        return ReportResponse(
            id=existing.id,
            post_id=existing.post_id,
            reason=existing.reason,
            created_at=existing.created_at,
        )
    report = Report(
        id=str(uuid4()),
        post_id=post_id,
        reporter_id=user.id,
        reason=body.reason,
        created_at=datetime.now(UTC),
    )
    db.add(report)
    db.commit()
    return ReportResponse(
        id=report.id,
        post_id=report.post_id,
        reason=report.reason,
        created_at=report.created_at,
    )
