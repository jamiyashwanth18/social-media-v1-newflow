"""US-020: the moderation report queue (AC-047, AC-048, NFR-006).
US-021: remove a reported post and resolve its report (AC-049, NFR-006).
"""

from datetime import UTC, datetime
from typing import Annotated

from fastapi import APIRouter, Depends, Path, Query
from sqlalchemy import select
from sqlalchemy.orm import Session, aliased

from app.auth import ADMIN_ROLE, current_user, revoke_user_sessions
from app.database import get_db
from app.errors import NOT_MODERATOR, NOT_SIGNED_IN, POST_NOT_FOUND, USER_NOT_FOUND
from app.models import Post, Report, User
from app.schemas import (
    ModerationRemovePostResponse,
    ModerationReportItem,
    ModerationReportsResponse,
    SuspendRequest,
    SuspendResponse,
)

router = APIRouter(prefix="/moderation", tags=["Moderation"])

PAGE_SIZE = 20


@router.get(
    "/reports",
    responses={
        NOT_SIGNED_IN.status_code: {"description": NOT_SIGNED_IN.detail},
        NOT_MODERATOR.status_code: {"description": NOT_MODERATOR.detail},
    },
)
def list_reports(
    user: Annotated[User, Depends(current_user)],
    db: Annotated[Session, Depends(get_db)],
    page: Annotated[int, Query(ge=1)] = 1,
) -> ModerationReportsResponse:
    """AC-047: reported posts with the reported content, who reported it, and any
    reason given. AC-048 / NFR-006: only an admin or moderator may open this queue; a
    regular member is refused.
    """
    if user.role != ADMIN_ROLE:
        raise NOT_MODERATOR

    Reporter = aliased(User)
    rows = db.execute(
        select(Report, Post, Reporter)
        .join(Post, Post.id == Report.post_id)
        .join(Reporter, Reporter.id == Report.reporter_id)
        .order_by(Report.created_at.desc())
        .offset((page - 1) * PAGE_SIZE)
        .limit(PAGE_SIZE + 1)
    ).all()
    has_more = len(rows) > PAGE_SIZE
    items = [
        ModerationReportItem(
            id=report.id,
            post_id=report.post_id,
            post_text=post.content,
            reporter_username=reporter.username or "",
            reason=report.reason,
            created_at=report.created_at,
            is_resolved=post.removed_at is not None,
        )
        for report, post, reporter in rows[:PAGE_SIZE]
    ]
    return ModerationReportsResponse(items=items, page=page, has_more=has_more)


@router.post(
    "/posts/{id}/remove",
    responses={
        NOT_SIGNED_IN.status_code: {"description": NOT_SIGNED_IN.detail},
        NOT_MODERATOR.status_code: {"description": NOT_MODERATOR.detail},
        POST_NOT_FOUND.status_code: {"description": POST_NOT_FOUND.detail},
    },
)
def remove_post(
    id: Annotated[str, Path()],
    user: Annotated[User, Depends(current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> ModerationRemovePostResponse:
    """AC-049: removes a reported post so it no longer appears on profiles, feeds, the
    explore timeline or search results, and marks the related report resolved.
    AC-048 / NFR-006: only an admin or moderator may do this; a regular member is
    refused.
    """
    if user.role != ADMIN_ROLE:
        raise NOT_MODERATOR
    post = db.get(Post, id)
    if post is None:
        raise POST_NOT_FOUND
    if post.removed_at is None:
        post.removed_at = datetime.now(UTC)
    report = db.scalars(
        select(Report).where(Report.post_id == id).order_by(Report.created_at.asc())
    ).first()
    db.commit()
    return ModerationRemovePostResponse(
        post_id=post.id,
        removed_at=post.removed_at,
        report_id=report.id if report else None,
        report_resolved=report is not None,
    )


@router.post(
    "/users/{id}/suspend",
    responses={
        NOT_SIGNED_IN.status_code: {"description": NOT_SIGNED_IN.detail},
        NOT_MODERATOR.status_code: {"description": NOT_MODERATOR.detail},
        USER_NOT_FOUND.status_code: {"description": USER_NOT_FOUND.detail},
    },
)
def suspend_user(
    id: Annotated[str, Path()],
    body: SuspendRequest,
    user: Annotated[User, Depends(current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> SuspendResponse:
    """AC-050: suspend the account named by `id`, ending its active sessions
    (NFR-004) so it can no longer sign in or post. AC-051: `lift=true` lifts an
    existing suspension instead, restoring its ability to sign in. AC-048/NFR-006:
    only an admin or moderator may do this; a regular member is refused.
    """
    if user.role != ADMIN_ROLE:
        raise NOT_MODERATOR
    target = db.get(User, id)
    if target is None:
        raise USER_NOT_FOUND
    target.is_suspended = not body.lift
    if not body.lift:
        revoke_user_sessions(db, target.id)
    db.commit()
    return SuspendResponse(user_id=target.id, is_suspended=target.is_suspended)
