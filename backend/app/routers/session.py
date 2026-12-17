"""US-002: sign out (AC-006, NFR-004).

POST /auth/login and GET /auth/me live in app/auth.py. This router adds the one
endpoint of this story that is not there: ending the current session.
"""

from typing import Annotated

from fastapi import APIRouter, Depends, status
from fastapi.security import HTTPAuthorizationCredentials
from sqlalchemy.orm import Session

from app.auth import BEARER_SCHEME, current_user, revoke_session
from app.database import get_db
from app.errors import NOT_SIGNED_IN
from app.models import User

router = APIRouter(prefix="/auth", tags=["Auth"])


@router.post(
    "/logout",
    status_code=status.HTTP_204_NO_CONTENT,
    responses={NOT_SIGNED_IN.status_code: {"description": NOT_SIGNED_IN.detail}},
)
def logout(
    user: Annotated[User, Depends(current_user)],
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(BEARER_SCHEME)],
    db: Annotated[Session, Depends(get_db)],
) -> None:
    """AC-006/NFR-004: revoke the caller's session. `current_user` already proved the
    token names a valid session, so `credentials` here is always present."""
    if credentials is not None:
        revoke_session(db, credentials.credentials)
    return None
