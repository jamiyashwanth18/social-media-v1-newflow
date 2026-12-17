"""US-018: in-app notifications for follows, likes and replies (AC-042, AC-043,
AC-044).

`create_notification` (used by US-018.2 in users.py/posts.py) is the one place a
follow, like or reply action records a notification row; both routes here only read
and update rows it created.
"""

from datetime import UTC, datetime
from typing import Annotated
from uuid import uuid4

from fastapi import APIRouter, Depends, Query
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.auth import current_user
from app.database import get_db
from app.errors import NOT_SIGNED_IN
from app.models import Notification, User
from app.schemas import (
    NotificationResponse,
    NotificationsMarkReadRequest,
    NotificationsMarkReadResponse,
    NotificationsResponse,
)

router = APIRouter(prefix="/notifications", tags=["Notifications"])

# No AC fixes a page size for notifications; this is an internal choice, not part
# of the contract (same choice as the home feed, app/routers/feed.py).
PAGE_SIZE = 20


def create_notification(
    db: Session,
    *,
    recipient_id: str,
    actor_id: str,
    type: str,
    post_id: str | None = None,
) -> None:
    """AC-042 / AC-043: record one activity involving `recipient_id`. A member acting
    on their own content (e.g. liking their own post) creates no notification: there
    is no one else to notify.
    """
    if recipient_id == actor_id:
        return
    db.add(
        Notification(
            id=str(uuid4()),
            recipient_id=recipient_id,
            actor_id=actor_id,
            type=type,
            post_id=post_id,
            created_at=datetime.now(UTC),
            is_read=False,
        )
    )


def _unread_count(db: Session, user_id: str) -> int:
    return (
        db.scalar(
            select(func.count())
            .select_from(Notification)
            .where(Notification.recipient_id == user_id, Notification.is_read.is_(False))
        )
        or 0
    )


@router.get(
    "",
    responses={NOT_SIGNED_IN.status_code: {"description": NOT_SIGNED_IN.detail}},
)
def list_notifications(
    user: Annotated[User, Depends(current_user)],
    db: Annotated[Session, Depends(get_db)],
    page: Annotated[int, Query(ge=1)] = 1,
) -> NotificationsResponse:
    """AC-042: the caller sees a notification that another member started following
    them. AC-043: the caller sees a notification identifying the member, the action
    (like or reply) and the relevant post. AC-044: each notification's `isRead` and
    the `unreadCount` reflect whether it has been marked read.
    """
    rows = db.execute(
        select(Notification, User)
        .join(User, User.id == Notification.actor_id)
        .where(Notification.recipient_id == user.id)
        .order_by(Notification.created_at.desc(), Notification.id.desc())
        .offset((page - 1) * PAGE_SIZE)
        .limit(PAGE_SIZE + 1)
    ).all()
    has_more = len(rows) > PAGE_SIZE
    items = [
        NotificationResponse(
            id=notification.id,
            type=notification.type,
            actor_username=actor.username or "",
            post_id=notification.post_id,
            created_at=notification.created_at,
            is_read=notification.is_read,
        )
        for notification, actor in rows[:PAGE_SIZE]
    ]
    return NotificationsResponse(
        items=items,
        unread_count=_unread_count(db, user.id),
        page=page,
        has_more=has_more,
    )


@router.post(
    "/read",
    responses={NOT_SIGNED_IN.status_code: {"description": NOT_SIGNED_IN.detail}},
)
def mark_notifications_read(
    body: NotificationsMarkReadRequest,
    user: Annotated[User, Depends(current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> NotificationsMarkReadResponse:
    """AC-044: mark the given notifications as read and return the caller's updated
    unread count. An id that does not belong to the caller, or does not exist, is
    silently ignored rather than failing the whole request.
    """
    if body.ids:
        rows = db.scalars(
            select(Notification).where(
                Notification.id.in_(body.ids), Notification.recipient_id == user.id
            )
        ).all()
        for notification in rows:
            notification.is_read = True
        db.commit()
    return NotificationsMarkReadResponse(unread_count=_unread_count(db, user.id))
