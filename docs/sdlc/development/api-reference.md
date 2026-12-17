# API Reference

> Maintained by QuorQ AI SDLC. Text between `sdlc:auto` markers is regenerated; anything outside them is yours and is kept.

<!-- sdlc:auto:start endpoints -->
| Method | Path | Handler | Source | Summary |
|---|---|---|---|---|
| DELETE | /account | delete_account | `backend/app/routers/account.py:54` | — |
| PATCH | /account/profile | update_profile | `backend/app/routers/account.py:20` | — |
| POST | /auth/login | login | `backend/app/auth.py:164` | AC-004: sign in with a correct email and password. AC-005/NFR-005: a wrong email, |
| POST | /auth/logout | logout | `backend/app/routers/session.py:21` | — |
| GET | /auth/me | me | `backend/app/auth.py:180` | — |
| POST | /auth/register | register | `backend/app/routers/auth.py:34` | — |
| GET | /feed/home | get_home_feed | `backend/app/routers/feed.py:21` | — |
| GET | /health | health | `backend/app/main.py:99` | Liveness probe, and the only route here that is not a stub. |
| POST | /posts | create_post | `backend/app/routers/posts.py:32` | — |
| DELETE | /posts/{post_id} | delete_post | `backend/app/routers/posts.py:118` | — |
| GET | /posts/{post_id} | get_post | `backend/app/routers/posts.py:61` | — |
| PATCH | /posts/{post_id} | update_post | `backend/app/routers/posts.py:85` | — |
| DELETE | /users/{id}/follow | unfollow_user | `backend/app/routers/users.py:144` | — |
| POST | /users/{id}/follow | follow_user | `backend/app/routers/users.py:104` | — |
| GET | /users/{username} | get_profile | `backend/app/routers/users.py:53` | — |
| GET | /users/{username}/posts | get_profile_posts | `backend/app/routers/users.py:76` | — |
<!-- sdlc:auto:end endpoints -->

<!-- sdlc:auto:start drift -->
**Designed but missing:**

- DELETE /posts/{id}
- DELETE /posts/{id}/like
- DELETE /replies/{id}
- GET /feed/explore
- GET /moderation/reports
- GET /notifications
- GET /posts/{id}
- GET /posts/{id}/replies
- PATCH /posts/{id}
- POST /moderation/posts/{id}/remove
- POST /moderation/users/{id}/suspend
- POST /notifications/read
- POST /posts/{id}/like
- POST /posts/{id}/replies
- POST /posts/{id}/report

**Code only:**

- DELETE /posts/{post_id}
- GET /posts/{post_id}
- PATCH /posts/{post_id}
<!-- sdlc:auto:end drift -->

<!-- sdlc:auto:start source -->
Generated from commit `3a20d37`
<!-- sdlc:auto:end source -->
