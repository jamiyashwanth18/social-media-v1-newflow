<!-- sdlc:auto:start adr -->
# ADR-0002: Use FastAPI 0.115 for Backend

Status: Accepted  
Date: 2026-12-08

## Context and Problem Statement

Which Backend technology does the project use? Decided in architecture v1.

## Considered Options

- FastAPI 0.115
- Django REST Framework
- Flask

## Decision Outcome

Chosen option: FastAPI 0.115, because Approved stack. Concise routers for the small action set (auth, posts, follows, likes, replies, reports, moderation) with automatic OpenAPI docs the React app builds against; dependency injection cleanly enforces owner/role checks and session validation.

## Consequences

Async handlers need care around blocking calls; business rules like password strength and the ~500-char limit are enforced in app code and DB constraints rather than a heavier framework's built-ins.
<!-- sdlc:auto:end adr -->