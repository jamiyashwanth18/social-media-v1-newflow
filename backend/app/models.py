"""SQLAlchemy models: one class per entity in the approved data model."""

from datetime import datetime

from sqlalchemy import Boolean, DateTime, ForeignKey, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class User(Base):
    __tablename__ = "users"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, nullable=False)
    email: Mapped[str] = mapped_column(String(255), nullable=False, unique=True)
    # Nullable: the scaffold's own seeded admin/smoke users (app/seed.py) are made
    # with only an email and a password, so a profile a member fills in at
    # registration (US-001) cannot be required at the column level.
    username: Mapped[str | None] = mapped_column(String(50), nullable=True, unique=True)
    display_name: Mapped[str | None] = mapped_column(String(100), nullable=True)
    bio: Mapped[str | None] = mapped_column(String(500), nullable=True)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    role: Mapped[str] = mapped_column(String(50), nullable=False)
    # US-002, AC-005/NFR-005: a suspended account can no longer sign in. Another story
    # sets this flag; sign-in and session validation only read it.
    is_suspended: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)


class UserSession(Base):
    """US-002: one row per sign-in. Sign-out (AC-006/NFR-004) and idle expiry
    (AC-007/NFR-003) are enforced against this table, not only against a bearer token,
    so a session can be ended server-side.
    """

    __tablename__ = "sessions"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, nullable=False)
    user_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id"), nullable=False)
    # The bearer token itself is never stored, only its hash: a leaked row cannot be
    # replayed as a valid session.
    token_hash: Mapped[str] = mapped_column(String(64), nullable=False, unique=True)
    last_seen_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    revoked_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)


class Post(Base):
    """A member's post (US-004). Field names follow the approved data model
    (docs/sdlc/architecture/data-model.md#posts): `content` is the post's text,
    `created_at` is the time it was published.
    """

    __tablename__ = "posts"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, nullable=False)
    author_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id"), nullable=False)
    content: Mapped[str] = mapped_column(String(500), nullable=False)
    is_edited: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    updated_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    # Soft delete: a removed post is excluded from the public list but keeps its row.
    removed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)


class Reply(Base):
    """US-016: a plain-text reply to a post (AC-038). `content` is the reply's text,
    `created_at` is the time it was posted.
    """

    __tablename__ = "replies"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, nullable=False)
    post_id: Mapped[str] = mapped_column(String(36), ForeignKey("posts.id"), nullable=False)
    author_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id"), nullable=False)
    content: Mapped[str] = mapped_column(String(280), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)


class Follow(Base):
    """US-011: one row per "follower follows followed" relationship (AC-026). A unique
    constraint on the pair keeps a repeated follow attempt from creating a duplicate
    (AC-026) instead of a second row the caller never asked for.
    """

    __tablename__ = "follows"
    __table_args__ = (UniqueConstraint("follower_id", "followed_id", name="uq_follows_pair"),)

    id: Mapped[str] = mapped_column(String(36), primary_key=True, nullable=False)
    follower_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id"), nullable=False)
    followed_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id"), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)


class Report(Base):
    """US-019: one row per "reporter reports post" (AC-045). A unique constraint on the
    pair keeps a repeated report from the same member creating a duplicate entry in the
    moderation queue (AC-046).
    """

    __tablename__ = "reports"
    __table_args__ = (UniqueConstraint("reporter_id", "post_id", name="uq_reports_pair"),)

    id: Mapped[str] = mapped_column(String(36), primary_key=True, nullable=False)
    post_id: Mapped[str] = mapped_column(String(36), ForeignKey("posts.id"), nullable=False)
    reporter_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id"), nullable=False)
    reason: Mapped[str | None] = mapped_column(String(500), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)


class Notification(Base):
    """US-018: one row per activity involving a member (AC-042, AC-043): another
    member followed them, liked one of their posts, or replied to it. `type` is
    `"follow"`, `"like"` or `"reply"`. `post_id` names the relevant post for a like
    or reply notification and is `null` for a follow notification, which has no post.
    `is_read` reflects AC-044: it becomes `true` once the recipient has marked it read.
    """

    __tablename__ = "notifications"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, nullable=False)
    recipient_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id"), nullable=False)
    actor_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id"), nullable=False)
    type: Mapped[str] = mapped_column(String(20), nullable=False)
    post_id: Mapped[str | None] = mapped_column(String(36), ForeignKey("posts.id"), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    is_read: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)


class Like(Base):
    """US-015: one row per "user likes post" relationship (AC-035, AC-037). A unique
    constraint on the pair keeps a repeated like from this same user from creating a
    second row, so liking the same post twice only counts once.
    """

    __tablename__ = "likes"
    __table_args__ = (UniqueConstraint("post_id", "user_id", name="uq_likes_pair"),)

    id: Mapped[str] = mapped_column(String(36), primary_key=True, nullable=False)
    post_id: Mapped[str] = mapped_column(String(36), ForeignKey("posts.id"), nullable=False)
    user_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id"), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
