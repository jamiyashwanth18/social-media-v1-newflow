# API Reference

> Maintained by QuorQ AI SDLC. Text between `sdlc:auto` markers is regenerated; anything outside them is yours and is kept.

<!-- sdlc:auto:start endpoints -->
| Method | Path | Handler | Source | Summary |
|---|---|---|---|---|
| DELETE | /account | delete_account | `backend/app/routers/account.py:54` | — |
| PATCH | /account/profile | update_profile | `backend/app/routers/account.py:20` | — |
| POST | /auth/login | login | `backend/app/auth.py:190` | AC-004: sign in with a correct email and password. AC-005: a wrong email or a |
| POST | /auth/logout | logout | `backend/app/routers/session.py:21` | — |
| GET | /auth/me | me | `backend/app/auth.py:211` | — |
| POST | /auth/register | register | `backend/app/routers/auth.py:34` | — |
| GET | /feed/explore | get_explore_feed | `backend/app/routers/feed.py:50` | — |
| GET | /feed/home | get_home_feed | `backend/app/routers/feed.py:21` | — |
| GET | /health | health | `backend/app/main.py:105` | Liveness probe, and the only route here that is not a stub. |
| POST | /moderation/posts/{id}/remove | remove_post | `backend/app/routers/moderation.py:73` | — |
| GET | /moderation/reports | list_reports | `backend/app/routers/moderation.py:29` | — |
| POST | /moderation/users/{id}/suspend | suspend_user | `backend/app/routers/moderation.py:110` | — |
| GET | /notifications | list_notifications | `backend/app/routers/notifications.py:73` | — |
| POST | /notifications/read | mark_notifications_read | `backend/app/routers/notifications.py:115` | — |
| POST | /posts | create_post | `backend/app/routers/posts.py:44` | — |
| DELETE | /posts/{post_id} | delete_post | `backend/app/routers/posts.py:144` | — |
| GET | /posts/{post_id} | get_post | `backend/app/routers/posts.py:85` | — |
| PATCH | /posts/{post_id} | update_post | `backend/app/routers/posts.py:111` | — |
| DELETE | /posts/{post_id}/like | unlike_post | `backend/app/routers/posts.py:202` | — |
| POST | /posts/{post_id}/like | like_post | `backend/app/routers/posts.py:170` | — |
| GET | /posts/{post_id}/replies | list_replies | `backend/app/routers/posts.py:267` | — |
| POST | /posts/{post_id}/replies | create_reply | `backend/app/routers/posts.py:226` | — |
| POST | /posts/{post_id}/report | report_post | `backend/app/routers/posts.py:301` | — |
| DELETE | /replies/{reply_id} | delete_reply | `backend/app/routers/replies.py:20` | — |
| DELETE | /users/{id}/follow | unfollow_user | `backend/app/routers/users.py:146` | — |
| POST | /users/{id}/follow | follow_user | `backend/app/routers/users.py:105` | — |
| GET | /users/{username} | get_profile | `backend/app/routers/users.py:54` | — |
| GET | /users/{username}/posts | get_profile_posts | `backend/app/routers/users.py:77` | — |
<!-- sdlc:auto:end endpoints -->

<!-- sdlc:auto:start drift -->
**Designed but missing:**

- DELETE /posts/{id}
- DELETE /posts/{id}/like
- DELETE /replies/{id}
- GET /posts/{id}
- GET /posts/{id}/replies
- PATCH /posts/{id}
- POST /posts/{id}/like
- POST /posts/{id}/replies
- POST /posts/{id}/report

**Code only:**

- DELETE /posts/{post_id}
- DELETE /posts/{post_id}/like
- DELETE /replies/{reply_id}
- GET /posts/{post_id}
- GET /posts/{post_id}/replies
- PATCH /posts/{post_id}
- POST /posts/{post_id}/like
- POST /posts/{post_id}/replies
- POST /posts/{post_id}/report
<!-- sdlc:auto:end drift -->

<!-- sdlc:auto:start source -->
Generated from commit `80352f1`
<!-- sdlc:auto:end source -->
