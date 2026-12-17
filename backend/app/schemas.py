"""Pydantic request and response models.

One pair per entity in the approved data model, plus the placeholder every
generated route returns until it has been implemented. Every model is an ApiModel,
so its JSON uses camelCase names (app/api_model.py).
"""

from datetime import datetime
from typing import Annotated

from pydantic import EmailStr, Field

from app.api_model import ApiModel


class StubResponse(ApiModel):
    """What a generated route returns until someone implements it.

    A stub that returns a typed body rather than raising keeps the service
    startable and its OpenAPI document complete, so the frontend can be built
    against the agreed shape while the handlers are still being written.
    """

    endpoint: str
    status: str = "not_implemented"
    detail: str = "Scaffolded from the approved API spec; no behaviour yet."


class MemberRead(ApiModel):
    """A member's public profile: the shape `/auth/register` and `/auth/me` return.

    Never carries the password or its hash (NFR-001): nothing here can leak it.
    """

    id: str
    email: EmailStr
    username: str
    display_name: str
    bio: str


class RegisterRequest(ApiModel):
    """Everything AC-001 needs to open an account. Every field is required (AC-003):
    an empty one fails validation rather than being stored as a blank.
    """

    email: EmailStr
    username: Annotated[str, Field(min_length=1)]
    display_name: Annotated[str, Field(min_length=1)]
    bio: Annotated[str, Field(min_length=1)]
    password: Annotated[str, Field(min_length=1)]


class RegisterResponse(ApiModel):
    """201 body of `/auth/register`: the new member and the session token that signs
    them in (AC-001). No password, in any form, is ever in here.
    """

    user: MemberRead
    token: str


class LoginRequest(ApiModel):
    """Everything POST /auth/login needs (AC-004). Both fields are required so a blank
    one fails validation (422) before the generic invalid-credentials check (AC-005)."""

    email: EmailStr
    password: Annotated[str, Field(min_length=1)]


class CurrentUser(ApiModel):
    """The signed-in member: what GET /auth/me returns, and the `user` of a login
    response. Never carries the password or its hash."""

    id: str
    email: EmailStr
    # Optional: the scaffold's own seeded admin/smoke users (app/seed.py) have none.
    username: str | None = None
    role: str


class LoginResponse(ApiModel):
    """200 body of POST /auth/login: the signed-in member and a session token
    (AC-004)."""

    user: CurrentUser
    token: str


class ProfileResponse(ApiModel):
    """200 body of `GET /users/{username}` (AC-011, AC-012): the public profile anyone,
    signed in or not, can see. Carries the follower/following counts `GET
    /users/{username}` also serves for US-005, even though this story does not show them.
    """

    username: str
    display_name: str
    bio: str
    followers_count: int
    following_count: int


class ProfileUpdateRequest(ApiModel):
    """Body of `PATCH /account/profile` (AC-015): the display name and/or bio to save.
    Both are optional so a caller can update just one; whichever is sent must still meet
    its own length rule. A bio over the allowed length fails validation (422, AC-016).
    """

    display_name: Annotated[str | None, Field(min_length=1, max_length=160)] = None
    bio: Annotated[str | None, Field(max_length=280)] = None


class PostCreateRequest(ApiModel):
    """Everything POST /posts needs (AC-017). `text` is required and capped at the
    ~500-character limit (AC-018); a blank value fails validation rather than being
    stored as an empty post (AC-019)."""

    text: Annotated[str, Field(min_length=1, max_length=500)]


class PostSummary(ApiModel):
    """One post in a member's public post list (AC-011): just enough to show it in a feed.

    Also the 201 body of `POST /posts` (AC-017): the published post, with its text and
    the time it was created.
    """

    id: str
    text: str
    published_at: datetime


class PostDetailResponse(ApiModel):
    """200 body of `GET /posts/{id}` (US-010): a single public post, with its like
    count and whether the caller liked it. `liked_by_viewer` is always `false` for a
    signed-out caller, since there is no one to have liked it. `is_edited` is `true`
    once the owner has saved an edit to it (AC-020).
    """

    id: str
    text: str
    published_at: datetime
    like_count: int
    liked_by_viewer: bool
    is_edited: bool


class PostUpdateRequest(ApiModel):
    """Body of `PATCH /posts/{id}` (AC-020): the post's new text. Capped at the same
    ~500-character limit as creation; a blank or over-limit value fails validation (422)
    before any ownership check runs.
    """

    text: Annotated[str, Field(min_length=1, max_length=500)]


class PostUpdateResponse(ApiModel):
    """200 body of `PATCH /posts/{id}` (AC-020): the post with its updated text, now
    marked as edited.
    """

    id: str
    text: str
    published_at: datetime
    is_edited: bool


class ProfilePostsResponse(ApiModel):
    """200 body of `GET /users/{username}/posts` (AC-011, AC-012): a public member's posts,
    newest first, one page at a time.
    """

    items: list[PostSummary]
    page: int
    has_more: bool


class ReplyCreateRequest(ApiModel):
    """Body of `POST /posts/{id}/replies` (AC-038). `text` is required and capped at the
    ~280-character reply limit; an empty value fails validation rather than being stored
    as an empty reply (AC-039)."""

    text: Annotated[str, Field(min_length=1, max_length=280)]


class ReplyResponse(ApiModel):
    """201 body of `POST /posts/{id}/replies` (AC-038), and one entry in the 200 body of
    `GET /posts/{id}/replies` (AC-038, US-010): a reply with its text, its author's
    username and the time it was created.
    """

    id: str
    text: str
    author_username: str
    published_at: datetime


class RepliesResponse(ApiModel):
    """200 body of `GET /posts/{id}/replies` (US-010, US-016): a post's replies, newest
    first, one page at a time.
    """

    items: list[ReplyResponse]
    page: int
    has_more: bool


class AccountDeleteRequest(ApiModel):
    """Body of `DELETE /account` (AC-008, AC-010): the caller must explicitly confirm
    the deletion. `confirm=false` (or omitted) leaves the account and data unchanged
    (AC-010); only `confirm=true` deletes it."""

    confirm: bool = False


class HomeFeedResponse(ApiModel):
    """200 body of `GET /feed/home` (AC-029, AC-030, AC-031): the signed-in caller's
    follow-based feed, newest first, 20 posts per page. `items` is empty when the
    caller follows nobody or those they follow have not posted (AC-030). `next_page`
    is the page number to request next, or `null` when this is the last page.
    """

    items: list[PostSummary]
    next_page: int | None


class ExploreFeedResponse(ApiModel):
    """200 body of `GET /feed/explore` (AC-032, AC-033, AC-034): recent public posts
    from across the service, newest first, 20 per page. Open to signed-in members and
    signed-out visitors alike (AC-033). `next_page` is the page number to request next,
    or `null` when this is the last page.
    """

    items: list[PostSummary]
    next_page: int | None


class LikeResponse(ApiModel):
    """Body of `POST /posts/{id}/like` (201 the first time, 200 when the caller had
    already liked it, AC-037) and of `DELETE /posts/{id}/like` (200, AC-036): the
    post's like count and whether the caller likes it after this call.
    """

    like_count: int
    liked_by_viewer: bool


class ReportCreateRequest(ApiModel):
    """Body of `POST /posts/{id}/report` (AC-045): an optional reason the reporter gives
    for flagging the post. Omitted entirely, the report is still recorded (TC-096).
    """

    reason: str | None = None


class ReportResponse(ApiModel):
    """201 body of `POST /posts/{id}/report` (AC-045): confirms the report was recorded.
    Reporting the same post again does not create a second entry in the moderation
    queue (AC-046); the same report is returned instead of a duplicate.
    """

    id: str
    post_id: str
    reason: str | None
    created_at: datetime


class NotificationResponse(ApiModel):
    """One entry in the 200 body of `GET /notifications` (AC-042, AC-043): an activity
    involving the caller. `type` is `"follow"`, `"like"` or `"reply"`. `post_id` names
    the relevant post for a like or reply notification (AC-043) and is `null` for a
    follow notification (AC-042), which has no post. `is_read` reflects AC-044: it
    becomes `true` once the notification has been marked read.
    """

    id: str
    type: str
    actor_username: str
    post_id: str | None
    created_at: datetime
    is_read: bool


class NotificationsResponse(ApiModel):
    """200 body of `GET /notifications` (AC-042, AC-043, AC-044): the caller's
    notifications, newest first, one page at a time, with the current unread count.
    """

    items: list[NotificationResponse]
    unread_count: int
    page: int
    has_more: bool


class NotificationsMarkReadRequest(ApiModel):
    """Body of `POST /notifications/read` (AC-044): the ids of the notifications to
    mark read."""

    ids: list[str]


class NotificationsMarkReadResponse(ApiModel):
    """200 body of `POST /notifications/read` (AC-044): the caller's unread count
    after the given notifications were marked read."""

    unread_count: int


class FollowResponse(ApiModel):
    """201 body of `POST /users/{id}/follow` (AC-026): confirms who is now followed.
    The follower and following counts themselves are read back from `GET
    /users/{username}`, so this does not repeat them.
    """

    followed_user_id: str


class ModerationReportItem(ApiModel):
    """One entry in the moderation queue (AC-047): the reported post's content, who
    reported it, and the reason they gave, if any. `is_resolved` is `true` once the
    reported post has been removed (AC-049), so a resolved report can be told apart
    from one still open.
    """

    id: str
    post_id: str
    post_text: str
    reporter_username: str
    reason: str | None
    created_at: datetime
    is_resolved: bool = False


class ModerationReportsResponse(ApiModel):
    """200 body of `GET /moderation/reports` (AC-047): the report queue, newest first,
    one page at a time. Open only to an admin or moderator (AC-048, NFR-006).
    """

    items: list[ModerationReportItem]
    page: int
    has_more: bool


class ModerationRemovePostResponse(ApiModel):
    """200 body of `POST /moderation/posts/{id}/remove` (AC-049): confirms the post was
    removed and its report resolved. Open only to an admin or moderator (NFR-006).
    """

    post_id: str
    removed_at: datetime
    report_id: str | None
    report_resolved: bool


class SuspendRequest(ApiModel):
    """Body of `POST /moderation/users/{id}/suspend` (AC-050, AC-051): omitted or
    `lift=false` suspends the account; `lift=true` lifts an existing suspension
    (TC-157)."""

    lift: bool = False


class SuspendResponse(ApiModel):
    """200 body of `POST /moderation/users/{id}/suspend` (AC-050, AC-051): the target
    account's id and its suspension state after this call. Open only to an admin or
    moderator (NFR-006).
    """

    user_id: str
    is_suspended: bool
