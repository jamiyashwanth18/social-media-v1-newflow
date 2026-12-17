"""Pydantic request and response models.

One pair per entity in the approved data model, plus the placeholder every
generated route returns until it has been implemented. Every model is an ApiModel,
so its JSON uses camelCase names (app/api_model.py).
"""

from datetime import datetime

from pydantic import EmailStr, Field, field_validator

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


class RegisterRequest(ApiModel):
    """What a visitor submits to create an account (US-001, AC-001)."""

    email: EmailStr
    username: str = Field(min_length=1, max_length=50)
    display_name: str = Field(min_length=1, max_length=100)
    bio: str = Field(min_length=1, max_length=280)
    password: str = Field(min_length=1)

    @field_validator("password")
    @classmethod
    def _minimum_strength(cls, value: str) -> str:
        """NFR-002: at least 8 characters, with a letter and a digit.

        Enforced here, on the request model, so a weak password never reaches a
        handler: FastAPI rejects it with a 422 that names the `password` field,
        before any route body runs (AC-003).
        """
        if (
            len(value) < 8
            or not any(c.isalpha() for c in value)
            or not any(c.isdigit() for c in value)
        ):
            raise ValueError(
                "Password must be at least 8 characters and include a letter and a digit."
            )
        return value


class MemberRead(ApiModel):
    """A signed-in member, returned by registration and by GET /auth/me.

    Never includes the password or its hash: NFR-001 keeps it out of every response,
    not only out of plain text.
    """

    id: str
    email: str
    username: str
    display_name: str
    bio: str
    role: str


class RegisterResponse(ApiModel):
    """201 body of POST /auth/register: the new member, already signed in."""

    token: str
    user: MemberRead


class DeleteAccountResponse(ApiModel):
    """Body of DELETE /account: confirms the account and its data were removed or
    anonymised and every active session was ended (AC-008, AC-009, NFR-004, NFR-007).
    """

    deleted: bool = True


class EditProfileRequest(ApiModel):
    """What a signed-in member submits to PATCH /account/profile (US-006, AC-015).

    `bio`'s `max_length` rejects a bio over the allowed length with a 422 naming the
    `bio` field, before the route body runs (AC-016).
    """

    display_name: str = Field(min_length=1, max_length=100)
    bio: str = Field(min_length=1, max_length=280)


class ProfileResponse(ApiModel):
    """Body of GET /users/{username}: the public profile (US-004, US-005), visible to a
    signed-in member and a logged-out visitor alike (AC-011, AC-012).
    """

    username: str
    display_name: str
    bio: str
    followers_count: int
    following_count: int


class FollowResponse(ApiModel):
    """Body of POST and DELETE /users/{id}/follow: confirms the follow relationship's
    current state after the call (AC-014).
    """

    following: bool


class PostCreateRequest(ApiModel):
    """What a signed-in member submits to POST /posts (US-007).

    No length or emptiness constraint here: AC-018 and AC-019 are each reported with
    their own message and a 400, not the generic 422 a Field constraint would produce,
    so the check runs in the route body instead.
    """

    text: str


class PostRead(ApiModel):
    """One post, as it appears in a member's public post list (AC-011), right after it
    is published (AC-017), or after its owner edits it (AC-020, US-008): `edited` is
    `True` once the owner has changed its text. `like_count` is how many members have
    liked it and `liked_by_me` is whether the caller is one of them (US-015, AC-035,
    AC-036), `False` and unaffected for a logged-out visitor.
    """

    id: str
    content: str
    created_at: datetime
    edited: bool = False
    like_count: int = 0
    liked_by_me: bool = False


class PostEditRequest(ApiModel):
    """What a signed-in member submits to PATCH /posts/{id} to edit their own post's
    text (US-008, AC-020).

    No length or emptiness constraint here: like `PostCreateRequest`, AC-020's character
    limit and empty-text checks are each reported with their own message and a 400, not
    the generic 422 a Field constraint would produce, so the check runs in the route body.
    """

    text: str


class DeletePostResponse(ApiModel):
    """Body of DELETE /posts/{id}: confirms the post was removed from its own endpoint,
    the owner's post list, every follower's home feed and the explore timeline (US-009,
    AC-022).
    """

    deleted: bool = True


class ProfilePostsResponse(ApiModel):
    """Body of GET /users/{username}/posts: the member's posts, paginated (AC-011,
    AC-012).
    """

    posts: list[PostRead]
    page: int
    page_size: int
    total: int


class HomeFeedResponse(ApiModel):
    """Body of GET /feed/home: the signed-in member's home feed, paginated 20 per page
    (US-013, AC-031) -- the posts of every member they follow, newest first (AC-029), an
    empty list when they follow nobody or those they follow have not posted (AC-030).
    """

    posts: list[PostRead]
    page: int
    page_size: int
    total: int


class ReplyCreateRequest(ApiModel):
    """What a signed-in member submits to POST /posts/{id}/replies (US-016).

    No length or emptiness constraint here: like `PostCreateRequest`, AC-039's character
    limit and empty-text checks are each reported with their own message and a 400, not
    the generic 422 a Field constraint would produce, so the check runs in the route body.
    """

    text: str


class ReplyRead(ApiModel):
    """One reply, as it appears under a post's reply list (AC-038): shows the replying
    member's username and the time it was created.
    """

    id: str
    post_id: str
    username: str
    content: str
    created_at: datetime


class RepliesResponse(ApiModel):
    """Body of GET /posts/{id}/replies: the post's replies, newest first (US-016,
    US-010).
    """

    replies: list[ReplyRead]


class DeleteReplyResponse(ApiModel):
    """Body of DELETE /replies/{id}: confirms the reply was removed from the post's
    reply list (US-017, AC-040).
    """

    deleted: bool = True


class ReportPostRequest(ApiModel):
    """What a signed-in member submits to POST /posts/{id}/report (US-019, AC-045).

    `reason` is optional: a report with no reason is still recorded (AC-045).
    """

    reason: str | None = None


class ReportPostResponse(ApiModel):
    """Body of POST /posts/{id}/report: confirms the report was recorded for the post,
    by the reporting member, with the reason they gave (US-019, AC-045). Reporting the
    same post again returns the same confirmation without duplicating it in the
    moderation queue (AC-046).
    """

    id: str
    post_id: str
    reporter_username: str
    reason: str | None = None
    created_at: datetime


class ModerationReportRead(ApiModel):
    """One entry in the moderation queue (US-020, AC-047): the reported post's own
    content, who reported it, and any reason they gave. `resolved` is `True` once the
    reported post has been removed (US-021, AC-049).
    """

    id: str
    post_id: str
    post_content: str
    reporter_username: str
    reason: str | None = None
    created_at: datetime
    resolved: bool = False


class ModerationReportsResponse(ApiModel):
    """Body of GET /moderation/reports: the moderation queue -- every recorded report,
    newest first, so AC-046's deduplication (one report per reporter/post pair) is
    visible in the list itself (US-019, AC-045, AC-046), and each entry shows the
    reported content, reporter and reason (US-020, AC-047). Open to an admin or
    moderator only; a regular member is refused (AC-048, NFR-006).
    """

    reports: list[ModerationReportRead]


class RemoveReportedPostResponse(ApiModel):
    """Body of POST /moderation/posts/{id}/remove: confirms the reported post was
    removed from every profile, feed, the explore timeline and search results, and
    that its report was marked resolved (US-021, AC-049).
    """

    removed: bool = True
    resolved: bool = True


class ExploreFeedResponse(ApiModel):
    """Body of GET /feed/explore: the public explore timeline, paginated 20 per page
    (US-014, AC-034) -- recent posts from across the service, newest first regardless of
    who the caller follows (AC-032), open to a logged-out visitor (AC-033).
    """

    posts: list[PostRead]
    page: int
    page_size: int
    total: int


class NotificationRead(ApiModel):
    """One in-app notification for the signed-in member (US-018): another member
    started following them (AC-042), or liked or replied to one of their posts
    (AC-043). `actor_username` names the member whose activity it is; `type` is
    `"follow"`, `"like"` or `"reply"`; `post_id` is set for a like or a reply
    notification and absent for a follow. `read` is `True` once the member has viewed
    their notifications (AC-044).
    """

    id: str
    type: str
    actor_username: str
    post_id: str | None = None
    read: bool = False
    created_at: datetime


class NotificationsResponse(ApiModel):
    """Body of GET /notifications: the signed-in member's notifications, newest first,
    with how many are unread (US-018, AC-042, AC-043, AC-044)."""

    notifications: list[NotificationRead]
    unread_count: int


class SuspendAccountResponse(ApiModel):
    """Body of POST /moderation/users/{id}/suspend: confirms the member's account is now
    suspended -- their active sessions ended, and sign-in and posting blocked until the
    suspension is lifted (US-022, AC-050, NFR-004).
    """

    id: str
    suspended: bool = True


class MarkNotificationsReadResponse(ApiModel):
    """Body of POST /notifications/read: confirms the signed-in member's unread
    notifications were marked as read, and the unread count now reflects it
    (US-018, AC-044)."""

    marked_read: bool = True
    unread_count: int
