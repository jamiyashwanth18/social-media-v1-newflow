"""US-006: a signed-in member edits their own display name and bio.
US-003: a signed-in member permanently deletes their account and data."""

from typing import Annotated

from fastapi import APIRouter, Depends, status
from fastapi.security import HTTPAuthorizationCredentials
from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from app.auth import BEARER_SCHEME, current_user
from app.database import get_db
from app.errors import BIO_TOO_LONG, DELETION_NOT_CONFIRMED, NOT_SIGNED_IN
from app.models import Follow, Like, Notification, Post, Reply, Report, User, UserSession
from app.schemas import AccountDeleteRequest, ProfileResponse, ProfileUpdateRequest

router = APIRouter(prefix="/account", tags=["Account"])


@router.patch(
    "/profile",
    responses={
        NOT_SIGNED_IN.status_code: {"description": NOT_SIGNED_IN.detail},
        BIO_TOO_LONG.status_code: {"description": BIO_TOO_LONG.detail},
    },
)
def update_profile(
    body: ProfileUpdateRequest,
    user: Annotated[User, Depends(current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> ProfileResponse:
    """AC-015: save the new display name and/or bio and return the updated profile.
    AC-016: a bio over the allowed length is rejected (422) and nothing is saved.

    The 422 for an oversized bio comes from `ProfileUpdateRequest`'s own
    `max_length` (Pydantic validation, raised before this body runs); `BIO_TOO_LONG`
    is declared on the route for the OpenAPI contract and covers the same case.
    """
    if body.display_name is not None:
        user.display_name = body.display_name
    if body.bio is not None:
        user.bio = body.bio
    db.commit()
    db.refresh(user)
    return ProfileResponse(
        username=user.username,
        display_name=user.display_name or "",
        bio=user.bio or "",
        followers_count=0,
        following_count=0,
    )


@router.delete(
    "",
    status_code=status.HTTP_204_NO_CONTENT,
    responses={
        NOT_SIGNED_IN.status_code: {"description": NOT_SIGNED_IN.detail},
        DELETION_NOT_CONFIRMED.status_code: {"description": DELETION_NOT_CONFIRMED.detail},
    },
)
def delete_account(
    body: AccountDeleteRequest,
    user: Annotated[User, Depends(current_user)],
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(BEARER_SCHEME)],
    db: Annotated[Session, Depends(get_db)],
) -> None:
    """AC-008/AC-009/NFR-007: permanently delete the caller's account, profile, posts,
    replies, likes and follow relationships (removed or anonymised), and end all of
    their active sessions (NFR-004), so signing in with the old credentials fails
    afterwards.

    AC-010: `confirm=false` (or omitted) is rejected (400) and nothing changes.
    """
    if not body.confirm:
        raise DELETION_NOT_CONFIRMED

    own_post_ids = select(Post.id).where(Post.author_id == user.id)

    # Notifications reference the user as actor or recipient, and reference the
    # user's own posts: all must go before the posts and the user row do, or the
    # foreign keys on `notifications` block the delete.
    db.execute(
        delete(Notification).where(
            (Notification.recipient_id == user.id)
            | (Notification.actor_id == user.id)
            | (Notification.post_id.in_(own_post_ids))
        )
    )
    # Likes and reports on the user's own posts (by other members) must go before
    # those posts do, in addition to the user's own likes/reports elsewhere.
    db.execute(delete(Like).where((Like.user_id == user.id) | (Like.post_id.in_(own_post_ids))))
    db.execute(
        delete(Report).where((Report.reporter_id == user.id) | (Report.post_id.in_(own_post_ids)))
    )
    # Replies the user wrote anywhere, and replies (by others) on the user's own posts.
    db.execute(
        delete(Reply).where((Reply.author_id == user.id) | (Reply.post_id.in_(own_post_ids)))
    )
    db.execute(delete(Post).where(Post.author_id == user.id))
    db.execute(
        delete(Follow).where((Follow.follower_id == user.id) | (Follow.followed_id == user.id))
    )
    db.execute(delete(UserSession).where(UserSession.user_id == user.id))
    db.delete(user)
    db.commit()
    return None
