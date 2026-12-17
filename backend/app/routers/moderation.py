"""US-020: the moderation report queue (AC-047, AC-048, NFR-006)."""

from typing import Annotated

from fastapi import APIRouter, Depends, Query
from sqlalchemy import select
from sqlalchemy.orm import Session, aliased

from app.auth import ADMIN_ROLE, current_user
from app.database import get_db
from app.errors import NOT_MODERATOR, NOT_SIGNED_IN
from app.models import Post, Report, User
from app.schemas import ModerationReportItem, ModerationReportsResponse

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
        )
        for report, post, reporter in rows[:PAGE_SIZE]
    ]
    return ModerationReportsResponse(items=items, page=page, has_more=has_more)
