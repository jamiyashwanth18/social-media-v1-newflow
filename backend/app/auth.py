"""Sign-in: an email and a password in, a bearer token out.

Part of the scaffold's test kit, so the seed script, the signed-in test client and the
smoke check have a real login from the first commit. The frontend and the API are on
different origins once deployed, so the token travels in the response body and comes back
as `Authorization: Bearer <token>`, never as a cookie.

Sessions, not a signed token: POST /auth/login and POST /auth/register (routers/auth.py)
each create a row in `sessions` and hand back a random token; only its SHA-256 hash is
stored (`token_hash`), so a leaked database row cannot be replayed. GET /auth/me looks the
token's hash up, refuses it when it is revoked, past its absolute lifetime, or idle for
longer than IDLE_TIMEOUT, and otherwise slides the idle window forward (US-001's "validates
session and idle expiry").
"""

import hashlib
import secrets
from datetime import UTC, datetime, timedelta
from typing import Annotated, Any
from uuid import uuid4

import bcrypt
from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api_model import ApiModel
from app.database import get_db
from app.errors import ACCOUNT_SUSPENDED, INVALID_CREDENTIALS, NOT_SIGNED_IN
from app.models import User, UserSession
from app.schemas import MemberRead

ADMIN_ROLE = "admin"
MODERATOR_ROLE = "moderator"
USER_ROLE = "user"
SESSION_LIFETIME = timedelta(hours=12)
IDLE_TIMEOUT = timedelta(minutes=30)

_bearer = HTTPBearer(auto_error=False)
# The users table may come from the approved data model, so its key is read, not assumed:
# an integer key is made by the database, a text key here.
_KEY_COLUMN = User.__mapper__.primary_key[0]
_KEY = User.__mapper__.get_property_by_column(_KEY_COLUMN).key

router = APIRouter(prefix="/auth", tags=["Auth"])


class LoginRequest(ApiModel):
    email: str
    password: str


class LoginResponse(ApiModel):
    # "token", not "access_token": one word reads the same in camelCase, and it is a name
    # the platform's smoke check looks for.
    token: str
    user: MemberRead


def _now() -> datetime:
    """Naive UTC: every timestamp in `sessions` is stored and compared this way, so it
    reads back the same under SQLite (local runs) and PostgreSQL (tests, deployments).
    """
    return datetime.now(UTC).replace(tzinfo=None)


def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()


def verify_password(password: str, hashed: str) -> bool:
    try:
        return bcrypt.checkpw(password.encode(), hashed.encode())
    except ValueError:  # not a bcrypt hash
        return False


def _hash_token(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()


def find_user(session: Session, email: str) -> User | None:
    return session.scalars(select(User).where(User.email == email)).first()


def find_user_by_username(session: Session, username: str) -> User | None:
    return session.scalars(select(User).where(User.username == username)).first()


def ensure_user(
    session: Session,
    *,
    email: str,
    password: str,
    role: str,
    username: str | None = None,
    display_name: str | None = None,
    bio: str = "",
) -> bool:
    """Create the user unless one with this email exists. True when it was created.

    The scaffold's seed script (app/seed.py) and test kit (tests/conftest.py) call this
    with only an email, a password and a role, so `username` and `display_name` fall back
    to the email's local part: good enough for a user nobody registered through the form,
    and still unique because the email they are derived from is.
    """
    if find_user(session, email) is not None:
        return False
    local_part = email.split("@", 1)[0]
    values: dict[str, Any] = {
        "email": email,
        "username": username or local_part,
        "display_name": display_name or local_part,
        "bio": bio,
        "password_hash": hash_password(password),
        "role": role,
    }
    if _KEY_COLUMN.type.python_type is str:
        values[_KEY] = str(uuid4())
    session.add(User(**values))
    session.flush()
    return True


def issue_session(session: Session, user: User) -> str:
    """Create a session row for `user` and return the raw token (only its hash is kept)."""
    token = secrets.token_urlsafe(32)
    now = _now()
    session.add(
        UserSession(
            id=str(uuid4()),
            user_id=getattr(user, _KEY),
            token_hash=_hash_token(token),
            created_at=now,
            last_active_at=now,
            expires_at=now + SESSION_LIFETIME,
        )
    )
    session.flush()
    return token


def _refused() -> HTTPException:
    return HTTPException(
        NOT_SIGNED_IN.status_code,
        NOT_SIGNED_IN.detail,
        headers={"WWW-Authenticate": "Bearer"},
    )


def current_session(
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(_bearer)],
    session: Annotated[Session, Depends(get_db)],
) -> UserSession:
    """The signed-in session record. POST /auth/logout depends on this (not on
    `current_user`): it needs the record itself, to revoke it.

    Refuses a token with no matching session, a revoked one, one past its absolute
    lifetime, or one idle for longer than IDLE_TIMEOUT (AC-007); otherwise slides the
    idle window forward and commits that, so the next call sees it too.
    """
    if credentials is None:
        raise _refused()
    record = session.scalars(
        select(UserSession).where(UserSession.token_hash == _hash_token(credentials.credentials))
    ).first()
    now = _now()
    if (
        record is None
        or record.revoked_at is not None
        or record.expires_at < now
        or record.last_active_at + IDLE_TIMEOUT < now
    ):
        raise _refused()
    record.last_active_at = now
    session.commit()
    return record


def current_user(
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(_bearer)],
    session: Annotated[Session, Depends(get_db)],
) -> User:
    """The signed-in user. Add `Depends(current_user)` to any route that needs one.

    Same checks as `current_session` (same token, same idle expiry), returning the
    user it belongs to rather than the session record.
    """
    record = current_session(credentials, session)
    user = session.get(User, record.user_id)
    if user is None:
        raise _refused()
    return user


def current_user_optional(
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(_bearer)],
    session: Annotated[Session, Depends(get_db)],
) -> User | None:
    """Like `current_user`, but `None` instead of raising when there is no valid
    session: for a route public to both a signed-in member and a visitor that still
    needs to know who, if anyone, is asking (US-015, AC-035, AC-036: `likedByMe`).
    """
    if credentials is None:
        return None
    try:
        return current_user(credentials, session)
    except HTTPException:
        return None


@router.post(
    "/login",
    responses={
        INVALID_CREDENTIALS.status_code: {"description": INVALID_CREDENTIALS.detail},
        ACCOUNT_SUSPENDED.status_code: {"description": ACCOUNT_SUSPENDED.detail},
    },
)
def login(body: LoginRequest, session: Annotated[Session, Depends(get_db)]) -> LoginResponse:
    """AC-004: correct credentials issue a session. AC-005, NFR-005: a wrong email and a
    wrong password both raise the exact same error, so neither reveals which was wrong.
    US-022, AC-051: once the credentials are confirmed correct, a suspended account is
    refused with its own message instead, rather than being signed in.
    """
    user = find_user(session, body.email.strip())
    if user is None or not verify_password(body.password, user.password_hash or ""):
        raise HTTPException(INVALID_CREDENTIALS.status_code, INVALID_CREDENTIALS.detail)
    if user.suspended:
        raise HTTPException(ACCOUNT_SUSPENDED.status_code, ACCOUNT_SUSPENDED.detail)
    token = issue_session(session, user)
    session.commit()
    return LoginResponse(token=token, user=MemberRead.model_validate(user))


@router.get("/me", responses={NOT_SIGNED_IN.status_code: {"description": NOT_SIGNED_IN.detail}})
def me(user: Annotated[User, Depends(current_user)]) -> MemberRead:
    return MemberRead.model_validate(user)
