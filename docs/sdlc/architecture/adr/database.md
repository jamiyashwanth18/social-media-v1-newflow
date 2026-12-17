<!-- sdlc:auto:start adr -->
# ADR-0003: Use PostgreSQL 16 for Database

Status: Accepted  
Date: 2026-12-08

## Context and Problem Statement

Which Database technology does the project use? Decided in architecture v1.

## Considered Options

- PostgreSQL 16
- MySQL
- SQLite

## Decision Outcome

Chosen option: PostgreSQL 16, because Approved stack. All data is relational (users, posts, replies, likes, follows, reports, notifications); the follow-based home feed, explore timeline, follower/like counts and the report queue are straightforward SQL. Cascading/anonymising deletes satisfy the account-deletion privacy need.

## Consequences

Without the removed cache, hot queries (explore, counts) rely on good indexes; acceptable at low-thousands scale and revisitable later.
<!-- sdlc:auto:end adr -->