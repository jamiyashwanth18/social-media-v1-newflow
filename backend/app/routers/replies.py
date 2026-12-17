"""US-017: delete a reply the caller owns (AC-040, AC-041, NFR-006).

A signed-in member deletes a reply they wrote; a reply owned by someone else is
refused. The route itself is a stub: no lookup or ownership check runs yet.
"""

from typing import Annotated

from fastapi import APIRouter, Depends, Path
from sqlalchemy.orm import Session

from app.auth import current_user
from app.database import get_db
from app.errors import NOT_REPLY_OWNER, NOT_SIGNED_IN, REPLY_NOT_FOUND
from app.models import Reply, User

router = APIRouter(prefix="/replies", tags=["Replies"])


@router.delete(
    "/{reply_id}",
    status_code=204,
    responses={
        NOT_SIGNED_IN.status_code: {"description": NOT_SIGNED_IN.detail},
        NOT_REPLY_OWNER.status_code: {"description": NOT_REPLY_OWNER.detail},
        REPLY_NOT_FOUND.status_code: {"description": REPLY_NOT_FOUND.detail},
    },
)
def delete_reply(
    reply_id: Annotated[str, Path()],
    user: Annotated[User, Depends(current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> None:
    """AC-040: the owner deletes their own reply, removing it from the post's reply
    list. AC-041 / NFR-006: a signed-in member who does not own the reply is refused.
    """
    reply = db.get(Reply, reply_id)
    if reply is None:
        raise REPLY_NOT_FOUND
    if reply.author_id != user.id:
        raise NOT_REPLY_OWNER
    db.delete(reply)
    db.commit()
    return None
