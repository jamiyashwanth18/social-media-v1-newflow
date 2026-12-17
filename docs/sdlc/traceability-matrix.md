# Traceability Matrix

> Maintained by QuorQ AI SDLC. Text between `sdlc:auto` markers is regenerated; anything outside them is yours and is kept.

<!-- sdlc:auto:start legend -->
Built from recorded links, not written by a model: requirement key → plan item (`source_stable_key`) → development ticket (`stable_key`) → the ticket's test steps → the last live deployment that started after the work finished. **AC tests** counts the story's acceptance criteria that have a test case, and those whose test cases all passed in the latest finished E2E run. **Tests** counts the tests written for the story, and **Result** how many last passed, how many failed and when, as of this page's generation; the Documentation tab shows them live.
<!-- sdlc:auto:end legend -->

<!-- sdlc:auto:start matrix -->
| Requirement | Epic | Title | Plan items | Sprint | Design | Code | Commits | Ticket | Test step | Tests | Result | AC tests | Deployed |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| US-001 | EPIC-001 | Register with email and password | US-001, US-001-T1, US-001-T2, US-001-T3 | 1 | GET /auth/me, POST /auth/register, api_backend, database, sessions, users, web_frontend | backend/alembic/versions/0002_profile_fields.py, backend/app/auth.py, backend/app/errors.py, backend/app/main.py, backend/app/models.py +10 more | e865e8c | delivered | succeeded | 0 | No tests | 0/3 tested · 0/3 passing | 1675ba2c0382 |
| US-002 | EPIC-001 | Sign in and sign out | US-002, US-002-T1, US-002-T2, US-002-T3 | 1 | GET /auth/me, POST /auth/login, POST /auth/logout, api_backend, database, sessions, users, web_frontend | .env.example, backend/alembic/versions/0003_sessions.py, backend/alembic/versions/0004_sessions.py, backend/app/auth.py, backend/app/errors.py +13 more | 99051fb | delivered | succeeded | 0 | No tests | 0/4 tested · 0/4 passing | 1675ba2c0382 |
| US-003 | EPIC-001 | Delete my own account and data | US-003 | 3 | DELETE /account, api_backend, database, follows, likes, posts, replies, sessions, users | — | — | not started | not run | 0 | No tests | 0/3 tested · 0/3 passing | — |
| US-004 | EPIC-002 | View a public member profile | US-004 | 1 | GET /users/{username}, GET /users/{username}/posts, api_backend, posts, users, web_frontend | backend/alembic/versions/0003_posts.py, backend/app/errors.py, backend/app/main.py, backend/app/models.py, backend/app/routers/users.py +8 more | 0a0226f | delivered | succeeded | 0 | No tests | 0/2 tested · 0/2 passing | 1675ba2c0382 |
| US-005 | EPIC-002 | See follower and following counts on a profile | US-005 | 2 | GET /users/{username}, api_backend, follows, users, web_frontend | — | — | not started | not run | 0 | No tests | 0/2 tested · 0/2 passing | — |
| US-006 | EPIC-002 | Edit my own profile details | US-006 | 2 | PATCH /account/profile, api_backend, users, web_frontend | — | — | not started | not run | 0 | No tests | 0/2 tested · 0/2 passing | — |
| US-007 | EPIC-003 | Post a short text thought | US-007, US-007-T1, US-007-T2, US-007-T3 | 2 | GET /posts/{id}, POST /posts, api_backend, database, posts, web_frontend | — | — | not started | not run | 0 | No tests | 0/3 tested · 0/3 passing | — |
| US-008 | EPIC-003 | Edit my own post | US-008 | 3 | PATCH /posts/{id}, api_backend, posts | — | — | not started | not run | 0 | No tests | 0/2 tested · 0/2 passing | — |
| US-009 | EPIC-003 | Delete my own post | US-009 | 3 | DELETE /posts/{id}, api_backend, posts | — | — | not started | not run | 0 | No tests | 0/2 tested · 0/2 passing | — |
| US-010 | EPIC-004 | Read posts without an account | US-010 | 5 | GET /feed/explore, GET /posts/{id}, GET /posts/{id}/replies, GET /users/{username}, posts, replies, users, web_frontend | — | — | not started | not run | 0 | No tests | 0/2 tested · 0/2 passing | — |
| US-011 | EPIC-005 | Follow another member | US-011 | 2 | POST /users/{id}/follow, api_backend, database, follows | — | — | not started | not run | 0 | No tests | 0/2 tested · 0/2 passing | — |
| US-012 | EPIC-005 | Unfollow a member | US-012 | 2 | DELETE /users/{id}/follow, api_backend, database, follows | — | — | not started | not run | 0 | No tests | 0/1 tested · 0/1 passing | — |
| US-013 | EPIC-006 | View my follow-based home feed | US-013, US-013-T1, US-013-T2, US-013-T3 | 3 | GET /feed/home, api_backend, database, follows, posts, web_frontend | — | — | not started | not run | 0 | No tests | 0/3 tested · 0/3 passing | — |
| US-014 | EPIC-007 | Browse recent posts in the explore timeline | US-014 | 4 | GET /feed/explore, api_backend, posts, web_frontend | — | — | not started | not run | 0 | No tests | 0/3 tested · 0/3 passing | — |
| US-015 | EPIC-008 | Like and unlike a post | US-015 | 4 | DELETE /posts/{id}/like, POST /posts/{id}/like, api_backend, database, likes | — | — | not started | not run | 0 | No tests | 0/3 tested · 0/3 passing | — |
| US-016 | EPIC-009 | Reply to a post | US-016 | 4 | GET /posts/{id}/replies, POST /posts/{id}/replies, api_backend, database, replies, web_frontend | — | — | not started | not run | 0 | No tests | 0/2 tested · 0/2 passing | — |
| US-017 | EPIC-009 | Delete my own reply | US-017 | 4 | DELETE /replies/{id}, api_backend, replies | — | — | not started | not run | 0 | No tests | 0/2 tested · 0/2 passing | — |
| US-018 | EPIC-010 | Receive in-app notifications for social activity | US-018, US-018-T1, US-018-T2, US-018-T3 | 5 | GET /notifications, POST /notifications/read, api_backend, database, notifications, web_frontend | — | — | not started | not run | 0 | No tests | 0/3 tested · 0/3 passing | — |
| US-019 | EPIC-011 | Report a post | US-019 | 4 | POST /posts/{id}/report, api_backend, database, reports | — | — | not started | not run | 0 | No tests | 0/2 tested · 0/2 passing | — |
| US-020 | EPIC-011 | Review the moderation report queue | US-020 | 5 | GET /moderation/reports, api_backend, posts, reports, web_frontend | — | — | not started | not run | 0 | No tests | 0/2 tested · 0/2 passing | — |
| US-021 | EPIC-011 | Remove a reported post | US-021 | 5 | POST /moderation/posts/{id}/remove, api_backend, posts, reports | — | — | not started | not run | 0 | No tests | 0/1 tested · 0/1 passing | — |
| US-022 | EPIC-011 | Suspend an account | US-022 | 6 | POST /moderation/users/{id}/suspend, api_backend, database, sessions, users | — | — | not started | not run | 0 | No tests | 0/2 tested · 0/2 passing | — |
<!-- sdlc:auto:end matrix -->
