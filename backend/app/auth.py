"""Sign-in, sign-out and session validation (US-002).

Sessions are rows in the `sessions` table, not a self-contained token: a bearer token
is an opaque random string, and only its SHA-256 is stored, so logout (AC-006) and
suspension (NFR-004) can end a session server-side, and idle expiry (AC-007, NFR-003)
can be checked against `last_seen_at` on every call. The frontend and the API are on
different origins once deployed, so the token travels in the response body and comes
back as `Authorization: Bearer <token>`, never as a cookie.
"""

import datetime as dt
import hashlib
import os
import secrets
from typing import Annotated, Any
from uuid import uuid4

import bcrypt
from fastapi import APIRouter, Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy import select, update
from sqlalchemy.orm import Session

from app.database import get_db
from app.errors import ACCOUNT_SUSPENDED, INVALID_CREDENTIALS, NOT_SIGNED_IN
from app.models import User, UserSession
from app.schemas import CurrentUser, LoginRequest, LoginResponse

ADMIN_ROLE = "admin"
USER_ROLE = "user"

_DEFAULT_IDLE_TIMEOUT_MINUTES = 30

BEARER_SCHEME = HTTPBearer(auto_error=False)
# The users table may come from the approved data model, so its key is read, not assumed:
# an integer key is made by the database, a text key here.
_KEY_COLUMN = User.__mapper__.primary_key[0]
_KEY = User.__mapper__.get_property_by_column(_KEY_COLUMN).key

router = APIRouter(prefix="/auth", tags=["Auth"])


def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()


def verify_password(password: str, hashed: str) -> bool:
    try:
        return bcrypt.checkpw(password.encode(), hashed.encode())
    except ValueError:  # not a bcrypt hash
        return False


def find_user(session: Session, email: str) -> User | None:
    return session.scalars(select(User).where(User.email == email)).first()


def ensure_user(session: Session, *, email: str, password: str, role: str) -> bool:
    """Create the user unless one with this email exists. True when it was created."""
    if find_user(session, email) is not None:
        return False
    values: dict[str, Any] = {
        "email": email,
        "password_hash": hash_password(password),
        "role": role,
    }
    if _KEY_COLUMN.type.python_type is str:
        values[_KEY] = str(uuid4())
    session.add(User(**values))
    session.flush()
    return True


def _idle_timeout() -> dt.timedelta:
    """NFR-003: the configured idle-expiry period. Read fresh (not cached at import) so
    it can be tuned, including by a test, without restarting the process."""
    raw = os.getenv("SESSION_IDLE_TIMEOUT_MINUTES", str(_DEFAULT_IDLE_TIMEOUT_MINUTES))
    try:
        minutes = float(raw)
    except ValueError:
        minutes = _DEFAULT_IDLE_TIMEOUT_MINUTES
    return dt.timedelta(minutes=minutes)


def _hash_token(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()


def _find_session(db: Session, token: str) -> UserSession | None:
    return db.scalars(
        select(UserSession).where(UserSession.token_hash == _hash_token(token))
    ).first()


def issue_session(db: Session, user: User) -> str:
    """Start a new session for `user` and return its bearer token (AC-004)."""
    token = secrets.token_urlsafe(32)
    now = dt.datetime.now(dt.UTC)
    db.add(
        UserSession(
            id=str(uuid4()),
            user_id=str(getattr(user, _KEY)),
            token_hash=_hash_token(token),
            last_seen_at=now,
            revoked_at=None,
        )
    )
    db.flush()
    return token


def revoke_session(db: Session, token: str) -> None:
    """AC-006/NFR-004: end the session the token names. A token that names no active
    session is left as it is: sign-out always succeeds for the caller."""
    record = _find_session(db, token)
    if record is not None and record.revoked_at is None:
        record.revoked_at = dt.datetime.now(dt.UTC)
        db.commit()


def revoke_user_sessions(db: Session, user_id: str) -> None:
    """AC-050/NFR-004: end every active session of `user_id` at once, so a member an
    admin/moderator suspends is signed out everywhere immediately. Does not commit:
    the caller commits alongside the rest of its change."""
    db.execute(
        update(UserSession)
        .where(UserSession.user_id == user_id, UserSession.revoked_at.is_(None))
        .values(revoked_at=dt.datetime.now(dt.UTC))
    )


def _as_aware(value: dt.datetime) -> dt.datetime:
    return value if value.tzinfo is not None else value.replace(tzinfo=dt.UTC)


def current_user(
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(BEARER_SCHEME)],
    db: Annotated[Session, Depends(get_db)],
) -> User:
    """The signed-in user (AC-006, AC-007). Add `Depends(current_user)` to any route
    that needs one."""
    if credentials is None:
        raise NOT_SIGNED_IN
    record = _find_session(db, credentials.credentials)
    if record is None or record.revoked_at is not None:
        raise NOT_SIGNED_IN

    now = dt.datetime.now(dt.UTC)
    if now - _as_aware(record.last_seen_at) > _idle_timeout():
        # AC-007/NFR-003: idle beyond the configured period. End it so it cannot be
        # reused, and the caller must sign in again.
        record.revoked_at = now
        db.commit()
        raise NOT_SIGNED_IN

    user = db.get(User, record.user_id)
    if user is None or user.is_suspended:
        # NFR-004: a suspended account's sessions no longer reach member-only pages.
        raise NOT_SIGNED_IN

    record.last_seen_at = now
    db.commit()
    return user


def current_user_optional(
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(BEARER_SCHEME)],
    db: Annotated[Session, Depends(get_db)],
) -> User | None:
    """US-010/US-015: the signed-in user when there is one, `None` for a signed-out
    caller. Used by routes that are public but personalize their response for a
    signed-in viewer (for example `liked_by_viewer` on `GET /posts/{id}`)."""
    if credentials is None:
        return None
    try:
        return current_user(credentials, db)
    except Exception:  # noqa: BLE001 - an invalid/expired token means "no viewer"
        return None


def _current_user(user: User) -> CurrentUser:
    return CurrentUser(
        id=str(getattr(user, _KEY)),
        email=user.email,
        username=getattr(user, "username", None),
        role=user.role,
    )


@router.post(
    "/login",
    responses={
        INVALID_CREDENTIALS.status_code: {"description": INVALID_CREDENTIALS.detail},
        ACCOUNT_SUSPENDED.status_code: {"description": ACCOUNT_SUSPENDED.detail},
    },
)
def login(body: LoginRequest, db: Annotated[Session, Depends(get_db)]) -> LoginResponse:
    """AC-004: sign in with a correct email and password. AC-005: a wrong email or a
    wrong password gets the same generic error, so neither is revealed to the caller.
    AC-051: a suspended account gets its own message instead, naming the reason."""
    user = find_user(db, body.email.strip())
    if user is None or not verify_password(body.password, user.password_hash):
        raise INVALID_CREDENTIALS
    if user.is_suspended:
        raise ACCOUNT_SUSPENDED
    token = issue_session(db, user)
    db.commit()
    return LoginResponse(user=_current_user(user), token=token)


@router.get(
    "/me",
    responses={NOT_SIGNED_IN.status_code: {"description": NOT_SIGNED_IN.detail}},
)
def me(user: Annotated[User, Depends(current_user)]) -> CurrentUser:
    return _current_user(user)
