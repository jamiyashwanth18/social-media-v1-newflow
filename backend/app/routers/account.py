"""US-006: a signed-in member edits their own display name and bio."""

from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.auth import current_user
from app.database import get_db
from app.errors import BIO_TOO_LONG, NOT_SIGNED_IN
from app.models import User
from app.schemas import ProfileResponse, ProfileUpdateRequest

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
