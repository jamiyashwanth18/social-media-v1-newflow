# API Reference

> Maintained by QuorQ AI SDLC. Text between `sdlc:auto` markers is regenerated; anything outside them is yours and is kept.

<!-- sdlc:auto:start endpoints -->
| Method | Path | Handler | Source | Summary |
|---|---|---|---|---|
| POST | /auth/login | login | `backend/app/auth.py:130` | — |
| GET | /auth/me | me | `backend/app/auth.py:138` | — |
| GET | /health | health | `backend/app/main.py:87` | Liveness probe, and the only route here that is not a stub. |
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
- GET /users/{username}
- GET /users/{username}/posts
- PATCH /account/profile
- PATCH /posts/{id}
- POST /auth/logout
- POST /auth/register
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
Generated from commit `b758b83`
<!-- sdlc:auto:end source -->
