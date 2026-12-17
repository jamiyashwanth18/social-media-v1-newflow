# Sprint Plan

> Maintained by QuorQ AI SDLC. Text between `sdlc:auto` markers is regenerated; anything outside them is yours and is kept.

<!-- sdlc:auto:start sprints -->
## Sprint 1: Sprint 1

Stand up authentication (register, sign-in/out) and public profile viewing.

Capacity: 20 points · Committed: 19

| Key | Type | Title | Points | Role | Depends on |
|---|---|---|---|---|---|
| US-001 | Story | Register with email and password | 8 | backend-agent | — |
| ↳ US-001-T1 | Task | Add users table migration with unique email/username constraints | — | backend-agent | — |
| ↳ US-001-T2 | Task | Implement registration endpoint with validation and password hashing | — | backend-agent | — |
| ↳ US-001-T3 | Task | Build registration form with inline validation feedback | — | frontend-agent | — |
| US-002 | Story | Sign in and sign out | 8 | backend-agent | US-001 |
| ↳ US-002-T1 | Task | Add sessions table with idle-expiry tracking | — | backend-agent | — |
| ↳ US-002-T2 | Task | Implement login/logout endpoints and expiry enforcement | — | backend-agent | — |
| ↳ US-002-T3 | Task | Build sign-in/sign-out UI with route guarding | — | frontend-agent | — |
| US-004 | Story | View a public member profile | 3 | frontend-agent | US-001 |

## Sprint 2: Sprint 2

Enable posting short text thoughts, following members, and profile editing.

Capacity: 20 points · Committed: 20

| Key | Type | Title | Points | Role | Depends on |
|---|---|---|---|---|---|
| US-005 | Story | See follower and following counts on a profile | 2 | frontend-agent | US-004, US-011 |
| US-006 | Story | Edit my own profile details | 3 | frontend-agent | US-001, US-004 |
| US-007 | Story | Post a short text thought | 8 | backend-agent | US-001 |
| ↳ US-007-T1 | Task | Add posts table migration with character-limit constraint | — | backend-agent | — |
| ↳ US-007-T2 | Task | Implement create/get post endpoints with validation | — | backend-agent | — |
| ↳ US-007-T3 | Task | Build post composer with character counter | — | frontend-agent | — |
| US-011 | Story | Follow another member | 5 | backend-agent | US-001, US-004 |
| US-012 | Story | Unfollow a member | 2 | backend-agent | US-011 |

## Sprint 3: Sprint 3

Add account deletion, the follow-based home feed, and post edit/delete.

Capacity: 20 points · Committed: 19

| Key | Type | Title | Points | Role | Depends on |
|---|---|---|---|---|---|
| US-003 | Story | Delete my own account and data | 5 | backend-agent | US-001, US-002 |
| US-008 | Story | Edit my own post | 3 | backend-agent | US-007 |
| US-009 | Story | Delete my own post | 3 | backend-agent | US-007 |
| US-013 | Story | View my follow-based home feed | 8 | backend-agent | US-007, US-011 |
| ↳ US-013-T1 | Task | Implement home feed query joining follows and posts with pagination | — | backend-agent | — |
| ↳ US-013-T2 | Task | Add indexes to support efficient feed queries | — | backend-agent | — |
| ↳ US-013-T3 | Task | Build paginated home feed page with empty state | — | frontend-agent | — |

## Sprint 4: Sprint 4

Ship the explore timeline, likes, replies, and post reporting.

Capacity: 20 points · Committed: 20

| Key | Type | Title | Points | Role | Depends on |
|---|---|---|---|---|---|
| US-014 | Story | Browse recent posts in the explore timeline | 5 | frontend-agent | US-007 |
| US-015 | Story | Like and unlike a post | 5 | backend-agent | US-007 |
| US-016 | Story | Reply to a post | 5 | backend-agent | US-007 |
| US-017 | Story | Delete my own reply | 2 | backend-agent | US-016 |
| US-019 | Story | Report a post | 3 | backend-agent | US-007 |

## Sprint 5: Sprint 5

Gate interactions for logged-out visitors, deliver notifications, and the moderation queue with post removal.

Capacity: 20 points · Committed: 19

| Key | Type | Title | Points | Role | Depends on |
|---|---|---|---|---|---|
| US-010 | Story | Read posts without an account | 3 | frontend-agent | US-004, US-007, US-013, US-014 |
| US-018 | Story | Receive in-app notifications for social activity | 8 | backend-agent | US-011, US-015, US-016 |
| ↳ US-018-T1 | Task | Add notifications table and generation triggers | — | backend-agent | — |
| ↳ US-018-T2 | Task | Implement notifications list and mark-as-read endpoints | — | backend-agent | — |
| ↳ US-018-T3 | Task | Build notifications panel with unread badge | — | frontend-agent | — |
| US-020 | Story | Review the moderation report queue | 5 | backend-agent | US-019 |
| US-021 | Story | Remove a reported post | 3 | backend-agent | US-020 |

## Sprint 6: Sprint 6

Give moderators the ability to suspend rule-breaking accounts.

Capacity: 20 points · Committed: 5

| Key | Type | Title | Points | Role | Depends on |
|---|---|---|---|---|---|
| US-022 | Story | Suspend an account | 5 | security-agent | US-020, US-002 |

## Unscheduled

_Nothing unscheduled._
<!-- sdlc:auto:end sprints -->
