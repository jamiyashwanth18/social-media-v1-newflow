"""Error responses the routes declare, one constant per error an endpoint can return.

A route's `responses=` points at a constant's `.status_code` and `.detail`; the agent who
writes the route's logic raises that same constant (`raise EMAIL_OR_USERNAME_TAKEN`), so
the OpenAPI document, the body the caller gets and the words in both never drift apart.
"""

from fastapi import HTTPException, status

# AC-002: a visitor registers with an email or username already on an account.
EMAIL_OR_USERNAME_TAKEN = HTTPException(
    status.HTTP_409_CONFLICT,
    "That email or username is already registered.",
)

# NFR-002 / AC-003: the password does not meet the minimum strength rule.
WEAK_PASSWORD = HTTPException(
    status.HTTP_422_UNPROCESSABLE_ENTITY,
    "That password does not meet the minimum strength rule.",
)

# GET /auth/me, POST /auth/logout: no valid session token, or the session has expired
# from idle time (AC-006, AC-007, NFR-003, NFR-004).
NOT_SIGNED_IN = HTTPException(
    status.HTTP_401_UNAUTHORIZED,
    "Sign in first.",
    headers={"WWW-Authenticate": "Bearer"},
)

# POST /auth/login: wrong email, wrong password, or a suspended account (AC-005, NFR-005).
# One message for all three so none of them is revealed to the caller.
INVALID_CREDENTIALS = HTTPException(
    status.HTTP_401_UNAUTHORIZED,
    "Incorrect email or password.",
)

# AC-011: GET /users/{username} or GET /users/{username}/posts for a username no
# account has.
USER_NOT_FOUND = HTTPException(
    status.HTTP_404_NOT_FOUND,
    "No member exists with this username.",
)

# AC-016: PATCH /account/profile with a bio longer than the allowed length.
BIO_TOO_LONG = HTTPException(
    status.HTTP_422_UNPROCESSABLE_ENTITY,
    "That bio is too long.",
)

# AC-027: POST /users/{id}/follow where {id} names the caller's own account.
CANNOT_FOLLOW_SELF = HTTPException(
    status.HTTP_400_BAD_REQUEST,
    "You cannot follow your own profile.",
)

# AC-026: POST /users/{id}/follow when the caller already follows that member.
ALREADY_FOLLOWING = HTTPException(
    status.HTTP_409_CONFLICT,
    "You already follow this member.",
)

# US-010: GET /posts/{id} for a post id no post has (never published, or removed).
POST_NOT_FOUND = HTTPException(
    status.HTTP_404_NOT_FOUND,
    "No post exists with this id.",
)

# AC-021 / AC-023 / NFR-006: PATCH or DELETE /posts/{id} where the caller is signed in
# but does not own the post.
NOT_POST_OWNER = HTTPException(
    status.HTTP_403_FORBIDDEN,
    "You can only edit or delete your own posts.",
)

# AC-010: DELETE /account sent without confirming the deletion (confirm is not true).
DELETION_NOT_CONFIRMED = HTTPException(
    status.HTTP_400_BAD_REQUEST,
    "Confirm the deletion before it can proceed.",
)

# AC-040: DELETE /replies/{id} for a reply id no reply has (never existed, or already
# deleted).
REPLY_NOT_FOUND = HTTPException(
    status.HTTP_404_NOT_FOUND,
    "No reply exists with this id.",
)

# AC-041 / NFR-006: DELETE /replies/{id} where the caller is signed in but does not
# own the reply.
NOT_REPLY_OWNER = HTTPException(
    status.HTTP_403_FORBIDDEN,
    "You can only delete your own replies.",
)

# AC-048 / NFR-006: GET /moderation/reports, POST /moderation/posts/{id}/remove and
# POST /moderation/users/{id}/suspend where the caller is signed in but is not an
# admin or moderator.
NOT_MODERATOR = HTTPException(
    status.HTTP_403_FORBIDDEN,
    "Only an admin or moderator can open the moderation queue.",
)

# AC-051: POST /auth/login for an account an admin/moderator has suspended. Unlike a
# wrong email or password (INVALID_CREDENTIALS), this names the reason.
ACCOUNT_SUSPENDED = HTTPException(
    status.HTTP_403_FORBIDDEN,
    "This account has been suspended.",
)
