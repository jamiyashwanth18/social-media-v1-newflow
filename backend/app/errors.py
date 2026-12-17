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

# GET /auth/me without a valid, unexpired session.
NOT_SIGNED_IN = HTTPException(
    status.HTTP_401_UNAUTHORIZED,
    "Sign in first.",
    headers={"WWW-Authenticate": "Bearer"},
)

# AC-011: GET /users/{username} or GET /users/{username}/posts for a username no
# account has.
USER_NOT_FOUND = HTTPException(
    status.HTTP_404_NOT_FOUND,
    "No member exists with this username.",
)
