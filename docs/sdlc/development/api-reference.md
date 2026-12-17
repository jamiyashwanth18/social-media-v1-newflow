# API Reference

> Maintained by QuorQ AI SDLC. Text between `sdlc:auto` markers is regenerated; anything outside them is yours and is kept.

<!-- sdlc:auto:start endpoints -->
| Method | Path | Handler | Source | Summary |
|---|---|---|---|---|
| POST | /auth/login | login | `backend/app/auth.py:164` | AC-004: sign in with a correct email and password. AC-005/NFR-005: a wrong email, |
| POST | /auth/logout | logout | `backend/app/routers/session.py:21` | — |
| GET | /auth/me | me | `backend/app/auth.py:180` | — |
| POST | /auth/register | register | `backend/app/routers/auth.py:34` | — |
| GET | /health | health | `backend/app/main.py:93` | Liveness probe, and the only route here that is not a stub. |
| GET | /users/{username} | get_profile | `backend/app/routers/users.py:31` | — |
| GET | /users/{username}/posts | get_profile_posts | `backend/app/routers/users.py:55` | — |
<!-- sdlc:auto:end endpoints -->

<!-- sdlc:auto:start drift -->
**Designed but missing:**

- DELETE /account
- DELETE /posts/{id}
- DELETE /posts/{id}/like
- DELETE /replies/{id}
- DELETE /users/{id}/follow
- GET /feed/explore
- GET /feed/home
- GET /moderation/reports
- GET /notifications
- GET /posts/{id}
- GET /posts/{id}/replies
- PATCH /account/profile
- PATCH /posts/{id}
- POST /moderation/posts/{id}/remove
- POST /moderation/users/{id}/suspend
- POST /notifications/read
- POST /posts
- POST /posts/{id}/like
- POST /posts/{id}/replies
- POST /posts/{id}/report
- POST /users/{id}/follow
<!-- sdlc:auto:end drift -->

<!-- sdlc:auto:start source -->
Generated from commit `1675ba2`
<!-- sdlc:auto:end source -->
