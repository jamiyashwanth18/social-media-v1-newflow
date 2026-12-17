"""US-013: the signed-in member's follow-based home feed (AC-029, AC-030, AC-031)."""

from typing import Annotated

from fastapi import APIRouter, Depends, Query
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.auth import current_user
from app.database import get_db
from app.errors import NOT_SIGNED_IN
from app.models import Follow, Post, User
from app.schemas import ExploreFeedResponse, HomeFeedResponse, PostSummary

router = APIRouter(prefix="/feed", tags=["Feed"])

# No AC fixes a page size; this is an internal choice, not part of the contract.
PAGE_SIZE = 20


@router.get(
    "/home",
    responses={NOT_SIGNED_IN.status_code: {"description": NOT_SIGNED_IN.detail}},
)
def get_home_feed(
    user: Annotated[User, Depends(current_user)],
    db: Annotated[Session, Depends(get_db)],
    page: Annotated[int, Query(ge=1)] = 1,
) -> HomeFeedResponse:
    """AC-029: posts from followed members, newest first. AC-030: an empty `items`
    list when the caller follows nobody or those they follow have no posts. AC-031:
    20 posts per page, with `next_page` pointing at the next page.
    """
    followed_ids = select(Follow.followed_id).where(Follow.follower_id == user.id)
    rows = db.scalars(
        select(Post)
        .where(Post.author_id.in_(followed_ids), Post.removed_at.is_(None))
        .order_by(Post.created_at.desc(), Post.id.desc())
        .offset((page - 1) * PAGE_SIZE)
        .limit(PAGE_SIZE + 1)
    ).all()
    has_more = len(rows) > PAGE_SIZE
    items = [
        PostSummary(id=post.id, text=post.content, published_at=post.created_at)
        for post in rows[:PAGE_SIZE]
    ]
    return HomeFeedResponse(items=items, next_page=page + 1 if has_more else None)


@router.get("/explore")
def get_explore_feed(
    db: Annotated[Session, Depends(get_db)],
    page: Annotated[int, Query(ge=1)] = 1,
) -> ExploreFeedResponse:
    """AC-032: recent public posts from across the service, newest first, regardless
    of who the caller follows. AC-033: open to a signed-out visitor, no session
    required. AC-034: 20 posts per page, with `next_page` pointing at the next page.
    """
    rows = db.scalars(
        select(Post)
        .where(Post.removed_at.is_(None))
        .order_by(Post.created_at.desc(), Post.id.desc())
        .offset((page - 1) * PAGE_SIZE)
        .limit(PAGE_SIZE + 1)
    ).all()
    has_more = len(rows) > PAGE_SIZE
    items = [
        PostSummary(id=post.id, text=post.content, published_at=post.created_at)
        for post in rows[:PAGE_SIZE]
    ]
    return ExploreFeedResponse(items=items, next_page=page + 1 if has_more else None)
