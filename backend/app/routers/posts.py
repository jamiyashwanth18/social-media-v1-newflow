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

from fastapi import APIRouter, Depends, Path
from sqlalchemy.orm import Session

from app.auth import current_user
from app.database import get_db
from app.errors import NOT_POST_OWNER, NOT_SIGNED_IN, POST_NOT_FOUND
from app.models import Post, User
from app.schemas import (
    PostCreateRequest,
    PostDetailResponse,
    PostSummary,
    PostUpdateRequest,
    PostUpdateResponse,
)

router = APIRouter(prefix="/posts", tags=["Posts"])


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


@router.get(
    "/{post_id}",
    responses={POST_NOT_FOUND.status_code: {"description": POST_NOT_FOUND.detail}},
)
def get_post(
    post_id: Annotated[str, Path()],
    db: Annotated[Session, Depends(get_db)],
) -> PostDetailResponse:
    """US-010: a public post, with its like count and whether the caller liked it. Public:
    no sign-in required. AC-022: a deleted post is reported as not found. Likes are
    not part of this sprint's work, so `like_count` and `liked_by_viewer` stay at their
    default values; `is_edited` reflects AC-020.
    """
    post = _find_post(db, post_id)
    return PostDetailResponse(
        id=post.id,
        text=post.content,
        published_at=post.created_at,
        like_count=0,
        liked_by_viewer=False,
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
