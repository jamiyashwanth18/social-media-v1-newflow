"""US-004: view a public member profile and their posts.

Both routes are public: no `current_user` dependency, so a logged-out visitor sees the
same thing a signed-in member does (AC-012).
"""

from datetime import UTC, datetime
from typing import Annotated
from uuid import uuid4

from fastapi import APIRouter, Depends, Path, Query, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.auth import current_user
from app.database import get_db
from app.errors import ALREADY_FOLLOWING, CANNOT_FOLLOW_SELF, NOT_SIGNED_IN, USER_NOT_FOUND
from app.models import Follow, Post, User
from app.routers.notifications import create_notification
from app.schemas import FollowResponse, PostSummary, ProfilePostsResponse, ProfileResponse

router = APIRouter(prefix="/users", tags=["Users"])

# No AC fixes a page size; this is an internal choice, not part of the contract.
PAGE_SIZE = 20


def _find_user(session: Session, username: str) -> User:
    user = session.scalars(select(User).where(User.username == username)).first()
    if user is None:
        raise USER_NOT_FOUND
    return user


def _find_user_by_id(session: Session, user_id: str) -> User:
    user = session.get(User, user_id)
    if user is None:
        raise USER_NOT_FOUND
    return user


def _followers_count(session: Session, user_id: str) -> int:
    return session.scalar(
        select(func.count()).select_from(Follow).where(Follow.followed_id == user_id)
    )


def _following_count(session: Session, user_id: str) -> int:
    return session.scalar(
        select(func.count()).select_from(Follow).where(Follow.follower_id == user_id)
    )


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

    US-011 owns the `follows` table the counts below come from.
    """
    user = _find_user(session, username)
    return ProfileResponse(
        username=user.username,
        display_name=user.display_name or "",
        bio=user.bio or "",
        followers_count=_followers_count(session, user.id),
        following_count=_following_count(session, user.id),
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


@router.post(
    "/{id}/follow",
    status_code=status.HTTP_201_CREATED,
    responses={
        NOT_SIGNED_IN.status_code: {"description": NOT_SIGNED_IN.detail},
        USER_NOT_FOUND.status_code: {"description": USER_NOT_FOUND.detail},
        CANNOT_FOLLOW_SELF.status_code: {"description": CANNOT_FOLLOW_SELF.detail},
        ALREADY_FOLLOWING.status_code: {"description": ALREADY_FOLLOWING.detail},
    },
)
def follow_user(
    id: Annotated[str, Path()],
    current: Annotated[User, Depends(current_user)],
    session: Annotated[Session, Depends(get_db)],
) -> FollowResponse:
    """AC-026: the signed-in caller follows the member named by `id`, their follower
    count increases by one and the caller's home feed includes their future posts
    (the feed itself reads this `follows` table; no other story-owned behaviour
    changes here). AC-027: following the caller's own `id` is refused.
    """
    if id == current.id:
        raise CANNOT_FOLLOW_SELF
    _find_user_by_id(session, id)
    already = session.scalars(
        select(Follow).where(Follow.follower_id == current.id, Follow.followed_id == id)
    ).first()
    if already is not None:
        raise ALREADY_FOLLOWING
    session.add(
        Follow(
            id=str(uuid4()),
            follower_id=current.id,
            followed_id=id,
            created_at=datetime.now(UTC),
        )
    )
    create_notification(session, recipient_id=id, actor_id=current.id, type="follow")
    session.commit()
    return FollowResponse(followed_user_id=id)


@router.delete(
    "/{id}/follow",
    status_code=status.HTTP_204_NO_CONTENT,
    responses={
        NOT_SIGNED_IN.status_code: {"description": NOT_SIGNED_IN.detail},
        USER_NOT_FOUND.status_code: {"description": USER_NOT_FOUND.detail},
    },
)
def unfollow_user(
    id: Annotated[str, Path()],
    current: Annotated[User, Depends(current_user)],
    session: Annotated[Session, Depends(get_db)],
) -> None:
    """AC-028: the signed-in caller stops following the member named by `id`; their
    follower count decreases by one and the caller's home feed no longer includes
    their posts. Calling this when the caller does not currently follow `id` is not
    an error: it leaves the (absent) relationship unchanged and still returns 204.
    """
    _find_user_by_id(session, id)
    existing = session.scalars(
        select(Follow).where(Follow.follower_id == current.id, Follow.followed_id == id)
    ).first()
    if existing is not None:
        session.delete(existing)
        session.commit()
    return None
