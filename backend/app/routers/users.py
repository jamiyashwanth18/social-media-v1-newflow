"""US-004: view a public member profile and their posts.

Both routes are public: no `current_user` dependency, so a logged-out visitor sees the
same thing a signed-in member does (AC-012).
"""

from typing import Annotated

from fastapi import APIRouter, Depends, Path, Query
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.errors import USER_NOT_FOUND
from app.models import Post, User
from app.schemas import PostSummary, ProfilePostsResponse, ProfileResponse

router = APIRouter(prefix="/users", tags=["Users"])

# No AC fixes a page size; this is an internal choice, not part of the contract.
PAGE_SIZE = 20


def _find_user(session: Session, username: str) -> User:
    user = session.scalars(select(User).where(User.username == username)).first()
    if user is None:
        raise USER_NOT_FOUND
    return user


@router.get(
    "/{username}",
    responses={USER_NOT_FOUND.status_code: {"description": USER_NOT_FOUND.detail}},
)
def get_profile(
    username: Annotated[str, Path()],
    session: Annotated[Session, Depends(get_db)],
) -> ProfileResponse:
    """AC-011: the member's username, display name, bio and follow counts. AC-012: no
    sign-in required.

    US-005 owns the `follows` table; until it exists, the counts this story does not
    show are reported as zero.
    """
    user = _find_user(session, username)
    return ProfileResponse(
        username=user.username,
        display_name=user.display_name or "",
        bio=user.bio or "",
        followers_count=0,
        following_count=0,
    )


@router.get(
    "/{username}/posts",
    responses={USER_NOT_FOUND.status_code: {"description": USER_NOT_FOUND.detail}},
)
def get_profile_posts(
    username: Annotated[str, Path()],
    session: Annotated[Session, Depends(get_db)],
    page: Annotated[int, Query(ge=1)] = 1,
) -> ProfilePostsResponse:
    """AC-011: the member's posts, newest first, one page at a time. AC-012: no sign-in
    required.
    """
    user = _find_user(session, username)
    rows = session.scalars(
        select(Post)
        .where(Post.author_id == user.id, Post.removed_at.is_(None))
        .order_by(Post.created_at.desc(), Post.id.desc())
        .offset((page - 1) * PAGE_SIZE)
        .limit(PAGE_SIZE + 1)
    ).all()
    has_more = len(rows) > PAGE_SIZE
    items = [
        PostSummary(id=post.id, text=post.content, published_at=post.created_at)
        for post in rows[:PAGE_SIZE]
    ]
    return ProfilePostsResponse(items=items, page=page, has_more=has_more)
