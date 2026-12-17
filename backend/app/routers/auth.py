"""US-001: register with email and password.

Creates the account, hashes the password, enforces the uniqueness and strength rules,
and signs the new member in with the same kind of bearer token `/auth/login` issues.
"""

from typing import Annotated
from uuid import uuid4

from fastapi import APIRouter, Depends, status
from sqlalchemy import or_, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.auth import USER_ROLE, hash_password, issue_session
from app.database import get_db
from app.errors import EMAIL_OR_USERNAME_TAKEN, WEAK_PASSWORD
from app.models import User
from app.schemas import MemberRead, RegisterRequest, RegisterResponse

router = APIRouter(prefix="/auth", tags=["Auth"])


def _is_strong_password(password: str) -> bool:
    """NFR-002: the minimum password strength rule. 8+ characters with at least one
    letter and one digit, the same rule `tests/helpers.strong_password` satisfies."""
    return (
        len(password) >= 8
        and any(c.isalpha() for c in password)
        and any(c.isdigit() for c in password)
    )


@router.post(
    "/register",
    status_code=status.HTTP_201_CREATED,
    responses={
        EMAIL_OR_USERNAME_TAKEN.status_code: {"description": EMAIL_OR_USERNAME_TAKEN.detail},
        WEAK_PASSWORD.status_code: {"description": WEAK_PASSWORD.detail},
    },
)
def register(
    body: RegisterRequest, session: Annotated[Session, Depends(get_db)]
) -> RegisterResponse:
    """AC-001: create the account and sign the member in. AC-002: reject a duplicate
    email or username. AC-003: reject a password below the minimum strength rule
    (required-field validation is the request model itself, app/schemas.py).
    """
    if not _is_strong_password(body.password):
        raise WEAK_PASSWORD

    taken = session.scalars(
        select(User).where(or_(User.email == body.email, User.username == body.username))
    ).first()
    if taken is not None:
        raise EMAIL_OR_USERNAME_TAKEN

    user = User(
        id=str(uuid4()),
        email=body.email,
        username=body.username,
        display_name=body.display_name,
        bio=body.bio,
        password_hash=hash_password(body.password),
        role=USER_ROLE,
    )
    session.add(user)
    try:
        session.commit()
    except IntegrityError:
        # A second request for the same email/username committed first; the earlier
        # select missed it.
        session.rollback()
        raise EMAIL_OR_USERNAME_TAKEN from None

    token = issue_session(session, user)
    session.commit()

    return RegisterResponse(
        user=MemberRead(
            id=user.id,
            email=user.email,
            username=user.username,
            display_name=user.display_name,
            bio=user.bio,
        ),
        token=token,
    )
