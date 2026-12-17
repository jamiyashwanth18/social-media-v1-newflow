# Architecture

> Maintained by QuorQ AI SDLC. Text between `sdlc:auto` markers is regenerated; anything outside them is yours and is kept.

<!-- sdlc:auto:start narrative -->
## Overview

### ARCH-COMP-WEB · approved · source: architecture:web_frontend

React 19 single-page app serving both public and member-facing screens.

Public and member-facing SPA: registration/sign-in, composing and editing posts, profiles, home feed, explore timeline, likes, replies, notifications, reporting and the moderation queue. Stores the opaque session token and sends it as Authorization: Bearer on every API call. Reads the API base URL from VITE_API_BASE_URL.

**Related:** REQ-ACCOUNTS, REQ-PROFILES, REQ-POSTS, REQ-FEEDS, REQ-LIKES-REPLIES, REQ-NOTIFICATIONS, REQ-MODERATION

### ARCH-COMP-API · approved · source: architecture:api_backend

Stateless FastAPI JSON API implementing all business logic and access control.

Stateless JSON API implementing all business logic: auth and session issuance/revocation, password hashing, posts/replies/likes/follows, feed and explore queries, notifications, reporting, and moderation with role and owner checks. Enforces the ~500-char post limit and bio length.

**Related:** REQ-ACCOUNTS, REQ-POSTS, REQ-FOLLOWING, REQ-FEEDS, REQ-LIKES-REPLIES, REQ-NOTIFICATIONS, REQ-MODERATION, NFR-006

### ARCH-COMP-DB · approved · source: architecture:database

Managed PostgreSQL 16 (AWS RDS) as the durable relational store for all entities.

Durable relational store for users, sessions, posts, replies, likes, follows, reports and notifications. Powers follow-based feed, explore timeline, follower/like counts and the report queue via SQL. Supports clean account/data deletion.

**Related:** REQ-POSTS, REQ-FOLLOWING, REQ-MODERATION, NFR-007

### ARCH-FLOW-AUTH · approved · source: architecture:critical-path:registration-signin

Registration and sign-in use bearer-token sessions, with hashed passwords and generic sign-in errors.

A visitor registers with unique email/username, display name, bio and a password meeting the strength rule. The password is hashed before storage, a session is created and its opaque token is returned in the login/registration response body. Sign-in validates credentials with a generic error, refuses suspended accounts, and issues a session. Sign-out revokes the token.

**Related:** NFR-001, NFR-002, NFR-003, NFR-005

### ARCH-FLOW-POST · approved · source: architecture:critical-path:create-post-feeds

A new post is validated, stored, and immediately fanned out into the author's profile, explore timeline, and followers' home feeds.

A signed-in, non-suspended member submits plain text within the ~500-char limit. The API validates length and non-empty, stores the post, and it immediately becomes visible on the author profile, the explore timeline, and in followers' home feeds via SQL joins on the follows table.

**Related:** REQ-POSTS, REQ-FEEDS, REQ-FOLLOWING

### ARCH-FLOW-MODERATION · approved · source: architecture:critical-path:report-review-moderate

Reports are deduplicated into a queue; admins/moderators can remove posts or suspend authors.

A member reports a post (deduplicated per reporter/post) which enters the queue. An admin/moderator opens the queue, removes a post (hiding it everywhere and resolving the report) or suspends the author, ending that author's sessions.

**Related:** REQ-MODERATION, NFR-004, NFR-006

### ARCH-ENTITIES · approved · source: architecture:entities

Eight relational entities back the full feature set: users, sessions, posts, replies, likes, follows, reports, notifications.

- users: id, email, username, display_name, bio, password_hash, role, status, created_at, deleted_at
- sessions: id, user_id, token_hash, created_at, last_active_at, expires_at, revoked_at
- posts: id, author_id, content, is_edited, created_at, updated_at, removed_at
- replies: id, post_id, author_id, content, created_at, removed_at
- likes: id, post_id, user_id, created_at
- follows: id, follower_id, followee_id, created_at
- reports: id, post_id, reporter_id, reason, status, created_at, resolved_at
- notifications: id, recipient_id, actor_id, type, post_id, read_at, created_at

**Related:** ARCH-COMP-DB

### ARCH-ENDPOINTS · approved · source: architecture:endpoints

24 REST endpoints implement the full API surface, each mapped to the user story (and NFR) it satisfies.

POST /auth/register (US-001); POST /auth/login (US-002, NFR-005); POST /auth/logout (US-002, NFR-004); GET /auth/me; DELETE /account (US-003, NFR-007); GET /users/{username} (US-004, US-005); GET /users/{username}/posts (US-004); PATCH /account/profile (US-006); POST /posts (US-007); PATCH /posts/{id} (US-008, NFR-006); DELETE /posts/{id} (US-009, NFR-006); GET /posts/{id} (US-010); GET /feed/home (US-013); GET /feed/explore (US-014); POST /users/{id}/follow (US-011); DELETE /users/{id}/follow (US-012); POST /posts/{id}/like (US-015); DELETE /posts/{id}/like (US-015); POST /posts/{id}/replies (US-016); GET /posts/{id}/replies (US-010, US-016); DELETE /replies/{id} (US-017, NFR-006); GET /notifications (US-018); POST /notifications/read (US-018); POST /posts/{id}/report (US-019); GET /moderation/reports (US-020, NFR-006); POST /moderation/posts/{id}/remove (US-021); POST /moderation/users/{id}/suspend (US-022, NFR-004).

**Related:** US-001, US-002, US-003, US-004, US-005, US-006, US-007, US-008, US-009, US-010, US-011, US-012, US-013, US-014, US-015, US-016, US-017, US-018, US-019, US-020, US-021, US-022, NFR-004, NFR-005, NFR-006, NFR-007

### ARCH-DEPLOY-NODES · approved · source: architecture:deployment-nodes

Three deployment nodes: static SPA on S3/CloudFront, FastAPI on ECS Fargate or EC2 behind an ALB, and managed PostgreSQL on RDS.

- Frontend Host (SPA origin): React static site served from S3 behind CloudFront, static build via Vite, served as static assets.
- API Service (API origin): FastAPI on AWS (ECS Fargate or EC2 behind an Application Load Balancer), Python 3.12 with Uvicorn.
- Database: Amazon RDS for PostgreSQL 16.

**Related:** ARCH-COMP-WEB, ARCH-COMP-API, ARCH-COMP-DB

### ARCH-TECH-DECISIONS · approved · source: architecture:technology-decisions

Architecture confirms the approved stack (React, FastAPI, PostgreSQL, AWS) and records the alternatives considered.

- Frontend: React 19 (alternatives considered: Vue, Svelte) -- built as a Vite SPA served from its own origin.
- Backend: FastAPI 0.115 (alternatives considered: Django REST Framework, Flask) -- concise routers with automatic OpenAPI docs and dependency-injection-based owner/role checks.
- Database: PostgreSQL 16 (alternatives considered: MySQL, SQLite) -- relational model suits users/posts/replies/likes/follows/reports/notifications; supports cascading/anonymising deletes.
- Cloud: AWS (alternatives considered: Google Cloud, Azure) -- hosts SPA (S3/CloudFront), API (Fargate/ALB) and managed PostgreSQL (RDS) with pay-as-you-go pricing and managed backups.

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
