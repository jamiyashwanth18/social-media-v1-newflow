# Architecture

> Maintained by QuorQ AI SDLC. Text between `sdlc:auto` markers is regenerated; anything outside them is yours and is kept.

<!-- sdlc:auto:start narrative -->
## Overview

### ARCH-SUMMARY · approved · source: architecture:summary

Lightweight text-only social network built on React 19 SPA + FastAPI 0.115 JSON API + PostgreSQL 16 (RDS), all on AWS. SPA and API are on separate origins, so auth uses an opaque bearer session token rather than cookies.

Members register, post short plain-text thoughts, follow others, like and reply, and get in-app notifications. Public posts, profiles, replies, and the explore timeline are readable by logged-out visitors. Admins/moderators handle a report queue, remove posts, and suspend accounts. Search and cache were removed from scope, so discovery is served by the explore timeline and all queries run directly against PostgreSQL.

**Related:** REQ-STACK

### ARCH-COMP-WEB · approved · source: architecture:component:web_frontend

React 19 SPA is the public- and member-facing client, covering registration, posting, profiles, feeds, likes, replies, notifications, reporting, and moderation queue views.

Stores the opaque session token and sends it as `Authorization: Bearer` on every API call. Reads the API base URL from `VITE_API_BASE_URL`.

### ARCH-COMP-API · approved · source: architecture:component:api_backend

FastAPI 0.115 stateless JSON API implements all business logic: auth/session issuance and revocation, password hashing, posts/replies/likes/follows, feed and explore queries, notifications, reporting, and moderation with role and owner checks.

Enforces the ~500-character post limit and bio length. All endpoints are stateless; session state lives in PostgreSQL.

### ARCH-COMP-DB · approved · source: architecture:component:database

PostgreSQL 16 on AWS RDS is the durable relational store for users, sessions, posts, replies, likes, follows, reports, and notifications.

Powers the follow-based feed, explore timeline, follower/like counts, and the report queue via SQL. Supports clean account/data deletion.

### ARCH-CP-AUTH · approved · source: architecture:critical-path:registration-and-signin

A visitor registers with unique email/username, display name, bio, and a password meeting the strength rule; the password is hashed before storage and a session token is returned in the response body.

Sign-in validates credentials with a generic error, refuses suspended accounts, and issues a session. Sign-out revokes the token.

**Related:** US-001, US-002, US-003

### ARCH-CP-POST · approved · source: architecture:critical-path:create-post-fanout

A signed-in, non-suspended member submits plain text within the ~500-char limit; the API validates length and non-emptiness, stores the post, and it becomes immediately visible on the author's profile, the explore timeline, and followers' home feeds.

Feed fan-out is query-time, via SQL joins on the `follows` table (no pre-computed fan-out/cache, matching the removal of Redis from scope).

**Related:** US-007, US-013, US-014

### ARCH-CP-MODERATION · approved · source: architecture:critical-path:report-review-moderate

A member reports a post (deduplicated per reporter/post), entering the moderation queue; an admin/moderator can remove the post (hiding it everywhere, resolving the report) or suspend the author (ending their sessions).

Deduplication is per reporter/post pair. Suspension ends the author's active sessions immediately.

**Related:** US-019, US-020, US-021, US-022

### ARCH-ENTITIES · approved · source: architecture:entities

Eight relational entities back the system: users, sessions, posts, replies, likes, follows, reports, and notifications.

- users: id, email, username, display_name, bio, password_hash, role, status, created_at, deleted_at
- sessions: id, user_id, token_hash, created_at, last_active_at, expires_at, revoked_at
- posts: id, author_id, content, is_edited, created_at, updated_at, removed_at
- replies: id, post_id, author_id, content, created_at, removed_at
- likes: id, post_id, user_id, created_at
- follows: id, follower_id, followee_id, created_at
- reports: id, post_id, reporter_id, reason, status, created_at, resolved_at
- notifications: id, recipient_id, actor_id, type, post_id, read_at, created_at

### ARCH-ENDPOINTS · approved · source: architecture:endpoints

24 REST endpoints cover auth/session, account management, profiles, posts, feeds, follows, likes, replies, notifications, reporting, and moderation.

Auth/account: POST /auth/register, POST /auth/login, POST /auth/logout, GET /auth/me, DELETE /account, PATCH /account/profile.
Profiles: GET /users/{username}, GET /users/{username}/posts.
Posts: POST /posts, PATCH /posts/{id}, DELETE /posts/{id}, GET /posts/{id}.
Feeds: GET /feed/home, GET /feed/explore.
Follows: POST /users/{id}/follow, DELETE /users/{id}/follow.
Likes: POST /posts/{id}/like, DELETE /posts/{id}/like.
Replies: POST /posts/{id}/replies, GET /posts/{id}/replies, DELETE /replies/{id}.
Notifications: GET /notifications, POST /notifications/read.
Moderation: POST /posts/{id}/report, GET /moderation/reports, POST /moderation/posts/{id}/remove, POST /moderation/users/{id}/suspend.

**Related:** US-001, US-002, US-003, US-004, US-005, US-006, US-007, US-008, US-009, US-010, US-011, US-012, US-013, US-014, US-015, US-016, US-017, US-018, US-019, US-020, US-021, US-022

### ARCH-DEPLOY · approved · source: architecture:deployment-nodes

Three deployment nodes: a static SPA origin, an API origin, and a managed database.

- Frontend Host (SPA origin): React static site built with Vite, served from S3 behind CloudFront.
- API Service (API origin): FastAPI on AWS, ECS Fargate or EC2 behind an Application Load Balancer, running Python 3.12 with Uvicorn.
- Database: Amazon RDS for PostgreSQL 16.

### ARCH-TECH-DECISIONS · approved · source: architecture:technology-decisions

Architecture reaffirms the approved stack (React 19, FastAPI 0.115, PostgreSQL 16, AWS) and records the alternatives considered for each.

- Frontend: React 19 (alternatives considered: Vue, Svelte) - Vite SPA served from its own origin; handles interactive feed/likes/replies/polled notifications and public pages readable by logged-out visitors.
- Backend: FastAPI 0.115 (alternatives considered: Django REST Framework, Flask) - concise routers for the small action set, automatic OpenAPI docs, dependency injection for owner/role checks and session validation.
- Database: PostgreSQL 16 (alternatives considered: MySQL, SQLite) - all data is relational; feed/explore/counts/report-queue are straightforward SQL; cascading/anonymising deletes satisfy account-deletion privacy need.
- Cloud: AWS (alternatives considered: Google Cloud, Azure) - hosts SPA (S3/CloudFront), FastAPI (Fargate/ALB), and managed PostgreSQL (RDS) in one place with pay-as-you-go pricing and managed backups.

**Related:** REQ-STACK
<!-- sdlc:auto:end narrative -->

<!-- sdlc:auto:start building-blocks -->
## Building Block View

| ID | Name | Technology | Responsibility | Depends on |
|---|---|---|---|---|
| web_frontend | React Web Frontend | React 19 | Public and member-facing SPA: registration/sign-in, composing and editing posts, profiles, home feed, explore timeline, likes, replies, notifications, reporting and the moderation queue. Stores the opaque session token and sends it as Authorization: Bearer on every API call. Reads the API base URL from VITE_API_BASE_URL. | api_backend |
| api_backend | FastAPI Backend API | FastAPI 0.115 | Stateless JSON API implementing all business logic: auth and session issuance/revocation, password hashing, posts/replies/likes/follows, feed and explore queries, notifications, reporting, and moderation with role and owner checks. Enforces the ~500-char post limit and bio length. | database |
| database | PostgreSQL Database | PostgreSQL 16 (AWS RDS) | Durable relational store for users, sessions, posts, replies, likes, follows, reports and notifications. Powers follow-based feed, explore timeline, follower/like counts and the report queue via SQL. Supports clean account/data deletion. | — |

```mermaid
graph TD
  c_web_frontend["React Web Frontend"]
  c_api_backend["FastAPI Backend API"]
  c_database["PostgreSQL Database"]
  c_web_frontend --> c_api_backend
  c_api_backend --> c_database
```
<!-- sdlc:auto:end building-blocks -->

<!-- sdlc:auto:start runtime -->
## Runtime View

### Registration and sign-in with bearer-token session

A visitor registers with unique email/username, display name, bio and a password meeting the strength rule. The password is hashed before storage, a session is created and its opaque token is returned in the login/registration response body. Sign-in validates credentials with a generic error, refuses suspended accounts, and issues a session. Sign-out revokes the token.

- **Components:** web_frontend, api_backend, database
- **Modules:** auth_router, auth_service, session_service, password_hasher, user_repository
- **Key functions:** register(email, username, display_name, bio, password), validate_password_strength(password), hash_password(password), login(email, password), create_session(user_id), get_current_user(bearer_token), logout(bearer_token)

```mermaid
sequenceDiagram
  participant U as Visitor
  participant F as React Frontend
  participant A as FastAPI
  participant D as PostgreSQL
  U->>F: Submit registration form
  F->>A: POST /auth/register
  A->>D: Check email and username unique
  D-->>A: Available
  A->>A: Validate strength then hash password
  A->>D: Insert user and session
  D-->>A: User and session token
  A-->>F: 201 with session token in body
  F->>F: Store token and send Bearer on calls
```

### Create a post and fan it into feeds

A signed-in, non-suspended member submits plain text within the ~500-char limit. The API validates length and non-empty, stores the post, and it immediately becomes visible on the author profile, the explore timeline, and in followers' home feeds via SQL joins on the follows table.

- **Components:** web_frontend, api_backend, database
- **Modules:** posts_router, post_service, post_repository, auth_dependency
- **Key functions:** create_post(author_id, content), validate_post_content(content), list_home_feed(user_id, page), list_explore(page)

```mermaid
sequenceDiagram
  participant M as Member
  participant F as React Frontend
  participant A as FastAPI
  participant D as PostgreSQL
  M->>F: Type post then submit
  F->>A: POST /posts with Bearer token
  A->>A: Resolve session then check length and non-empty
  A->>D: Insert post
  D-->>A: Post row
  A-->>F: 201 post
  F->>A: GET /feed/home for updated feed
  A->>D: Select posts from followed authors ordered desc
  D-->>A: Page of posts
  A-->>F: Feed page
```

### Report, review and moderate a post

A member reports a post (deduplicated per reporter/post) which enters the queue. An admin/moderator opens the queue, removes a post (hiding it everywhere and resolving the report) or suspends the author, ending that author's sessions.

- **Components:** web_frontend, api_backend, database
- **Modules:** reports_router, moderation_router, moderation_service, report_repository, session_service, role_dependency
- **Key functions:** report_post(reporter_id, post_id, reason), list_report_queue(page), remove_post(post_id), suspend_account(user_id), revoke_all_sessions(user_id)

```mermaid
sequenceDiagram
  participant Mod as Moderator
  participant F as React Frontend
  participant A as FastAPI
  participant D as PostgreSQL
  Mod->>F: Open moderation queue
  F->>A: GET /moderation/reports with Bearer token
  A->>A: Require admin or moderator role
  A->>D: Select open reports with post and reporter
  D-->>A: Report rows
  A-->>F: Queue
  Mod->>F: Suspend author
  F->>A: POST /moderation/users/{id}/suspend
  A->>D: Set status suspended and delete sessions
  D-->>A: Updated
  A-->>F: 200 suspended
```
<!-- sdlc:auto:end runtime -->

<!-- sdlc:auto:start deployment-view -->
## Deployment View

| Name | Service | Runtime | Scaling | Environment |
|---|---|---|---|---|
| Frontend Host (SPA origin) | React static site served from S3 behind CloudFront | Static build (Vite), served as static assets | CDN edge caching | dev |
| API Service (API origin) | FastAPI on AWS (ECS Fargate or EC2 behind an Application Load Balancer) | Python 3.12 with Uvicorn | 1 task in dev, horizontally scalable | dev |
| Database | Amazon RDS for PostgreSQL 16 | PostgreSQL 16 | Single instance (db.t-class) in dev, automated backups | dev |

| Source | Target | Protocol |
|---|---|---|
| Frontend Host (SPA origin) | API Service (API origin) | HTTPS |
| API Service (API origin) | Database | TLS (PostgreSQL wire protocol) |

```mermaid
graph LR
  n_Frontend_Host__SPA_origin_["Frontend Host (SPA origin)<br/>React static site served from S3 behind CloudFront"]
  n_API_Service__API_origin_["API Service (API origin)<br/>FastAPI on AWS (ECS Fargate or EC2 behind an Application Load Balancer)"]
  n_Database["Database<br/>Amazon RDS for PostgreSQL 16"]
  n_Frontend_Host__SPA_origin_ -->|"HTTPS"| n_API_Service__API_origin_
  n_API_Service__API_origin_ -->|"TLS (PostgreSQL wire protocol)"| n_Database
```
<!-- sdlc:auto:end deployment-view -->

<!-- sdlc:auto:start decisions -->
## Architecture Decisions

| Layer | Choice | ADR |
|---|---|---|
| Frontend | React 19 | [ADR-0001](adr/frontend.md) |
| Backend | FastAPI 0.115 | [ADR-0002](adr/backend.md) |
| Database | PostgreSQL 16 | [ADR-0003](adr/database.md) |
| Cloud | AWS | [ADR-0004](adr/cloud.md) |
<!-- sdlc:auto:end decisions -->

<!-- sdlc:auto:start links -->
## Related Documents

- [Data Model](data-model.md)
- [API Specification](api/openapi.yaml)
- [Architecture Decision Records](adr/README.md)
<!-- sdlc:auto:end links -->
