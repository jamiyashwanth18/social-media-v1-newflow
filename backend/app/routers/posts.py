"""US-007: publish a short plain-text post (AC-017, AC-018, AC-019).

A signed-in member submits plain text up to ~500 characters; an empty or over-limit
body is rejected by the request model itself (`PostCreateRequest`), before any handler
code runs.
"""

from datetime import UTC, datetime
from typing import Annotated
from uuid import uuid4

from fastapi import APIRouter, Depends, Path
from sqlalchemy.orm import Session

from app.auth import current_user
from app.database import get_db
from app.errors import NOT_SIGNED_IN, POST_NOT_FOUND
from app.models import Post, User
from app.schemas import PostCreateRequest, PostDetailResponse, PostSummary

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


@router.get(
    "/{post_id}",
    responses={POST_NOT_FOUND.status_code: {"description": POST_NOT_FOUND.detail}},
)
def get_post(
    post_id: Annotated[str, Path()],
    db: Annotated[Session, Depends(get_db)],
) -> PostDetailResponse:
    """US-010: a public post, with its like count and whether the caller liked it. Public:
    no sign-in required. Scaffolded: no persistence yet.
    """
    return PostDetailResponse(
        id=post_id,
        text="",
        published_at=datetime.now(UTC),
        like_count=0,
        liked_by_viewer=False,
    )
