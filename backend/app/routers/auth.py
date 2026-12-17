"""Registration (US-001): the one endpoint of this story that is not already part of
the auth test kit (app/auth.py owns POST /auth/login and GET /auth/me).

Creates the account and signs the new member in the same way POST /auth/login does: a
session row, its hash kept, its raw token handed back once.
"""

from typing import Annotated
from uuid import uuid4

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.auth import (
    USER_ROLE,
    _now,
    current_session,
    find_user,
    find_user_by_username,
    hash_password,
    issue_session,
)
from app.database import get_db
from app.errors import (
    EMAIL_ALREADY_REGISTERED,
    NOT_SIGNED_IN,
    USERNAME_ALREADY_REGISTERED,
    WEAK_PASSWORD,
)
from app.models import User, UserSession
from app.schemas import MemberRead, RegisterRequest, RegisterResponse

router = APIRouter(prefix="/auth", tags=["Auth"])

DbSession = Annotated[Session, Depends(get_db)]


@router.post(
    "/register",
    status_code=status.HTTP_201_CREATED,
    responses={
        status.HTTP_409_CONFLICT: {
            "description": f"{EMAIL_ALREADY_REGISTERED.detail} / {USERNAME_ALREADY_REGISTERED.detail}"
        },
        status.HTTP_422_UNPROCESSABLE_ENTITY: {
            "description": f"{WEAK_PASSWORD.detail} Or a required field was left blank."
        },
    },
)
def register(body: RegisterRequest, db: DbSession) -> RegisterResponse:
    """AC-001: creates the account and signs the member in. AC-002: the email and the
    username are each checked against the existing accounts, so the visitor is told
    which one is already in use. AC-003's password-strength and blank-field checks
    already ran, in `RegisterRequest` (schemas.py), before this body runs.
    """
    email = body.email.strip()
    username = body.username.strip()
    if find_user(db, email) is not None:
        raise HTTPException(EMAIL_ALREADY_REGISTERED.status_code, EMAIL_ALREADY_REGISTERED.detail)
    if find_user_by_username(db, username) is not None:
        raise HTTPException(
            USERNAME_ALREADY_REGISTERED.status_code, USERNAME_ALREADY_REGISTERED.detail
        )
    user = User(
        id=str(uuid4()),
        email=email,
        username=username,
        display_name=body.display_name.strip(),
        bio=body.bio.strip(),
        password_hash=hash_password(body.password),
        role=USER_ROLE,
    )
    db.add(user)
    db.flush()
    token = issue_session(db, user)
    db.commit()
    return RegisterResponse(token=token, user=MemberRead.model_validate(user))


@router.post(
    "/logout",
    status_code=status.HTTP_204_NO_CONTENT,
    responses={NOT_SIGNED_IN.status_code: {"description": NOT_SIGNED_IN.detail}},
)
def logout(record: Annotated[UserSession, Depends(current_session)], db: DbSession) -> None:
    """AC-006, NFR-004: revokes the caller's current session, so the same token can no
    longer reach a member-only page (GET /auth/me's `current_session` refuses a revoked
    one). Returns 204 with no body: the caller only needs to know the call succeeded.
    """
    record.revoked_at = _now()
    db.commit()
