# Planning

> Maintained by QuorQ AI SDLC. Text between `sdlc:auto` markers is regenerated; anything outside them is yours and is kept.

<!-- sdlc:auto:start narrative -->
### EPIC-001 · approved · source: planning:EPIC-001

Provide secure email/password registration and sign-in, and let members permanently delete their own account and data.

Assumptions: two roles exist (regular members and admins/moderators); the product is free with no payments/billing/paid plans in any version; a standard data-protection baseline applies, letting a member delete their account and associated personal data.

**Related:** US-001, US-002, US-003

### EPIC-002 · approved · source: planning:EPIC-002

Every member has a public profile showing username, display name, short bio, their posts, and follower/following counts, visible to anyone including logged-out visitors.

Assumption: auth is email/password; profile fields are username, display name and short bio.

**Related:** US-004, US-005, US-006

### EPIC-003 · approved · source: planning:EPIC-003

Members can post short plain-text thoughts (~500-char limit) and edit or delete their own posts.

Assumption: posts are plain text with a ~500-character limit; hashtags/mentions not supported in v1. Out of scope for this version: image/video/audio posts and reposting/resharing.

**Related:** US-007, US-008, US-009

### EPIC-004 · approved · source: planning:EPIC-004

All posts, profiles, and replies are publicly visible including to logged-out visitors, who must register to interact (post, follow, like, reply, report).

Visitors can browse without an account but are gated from interactions.

**Related:** US-010

### EPIC-005 · approved · source: planning:EPIC-005

Members can follow and unfollow other members; follow relationships drive the personal home feed and the follower/following counts on profiles.

**Related:** US-011, US-012

### EPIC-006 · approved · source: planning:EPIC-006

A signed-in member's home feed shows recent posts from the members they follow, in reverse chronological order.

**Related:** US-013

### EPIC-007 · approved · source: planning:EPIC-007

A public explore timeline shows recent posts from across the service, available to members and logged-out visitors, for discovery.

Assumption: dedicated user/post search was part of the confirmed understanding but is out of scope for this version because the suggested search engine was removed from the stack; discovery in v1 is served by the explore timeline alone.

**Related:** US-014

### EPIC-008 · approved · source: planning:EPIC-008

Members can like and unlike posts; each post shows its like count, and liking a post notifies the author.

**Related:** US-015

### EPIC-009 · approved · source: planning:EPIC-009

Members can reply to and comment on posts with short plain text; replies are publicly visible and replying notifies the post's author.

**Related:** US-016, US-017

### EPIC-010 · approved · source: planning:EPIC-010

Members receive in-app notifications for new followers, likes on their posts, and replies to their posts.

Assumption: in-app notifications only -- no email or SMS notifications in v1.

**Related:** US-018

### EPIC-011 · approved · source: planning:EPIC-011

Members can report posts they find inappropriate; admins/moderators review a report queue and can remove posts or suspend accounts.

Assumption: two roles -- regular members and admins/moderators. A suspended account cannot sign in or post until the suspension is lifted.

**Related:** US-019, US-020, US-021, US-022

### PLAN-SPRINT-1 · approved · source: plan:Sprint 1

Sprint 1 goal: stand up authentication (register, sign-in/out) and public profile viewing. Capacity 20 points.

Story-to-sprint mapping inferred from the sprint goal text matching story titles (plan items were not individually tagged by sprint in the input). Delivered scope per development input: US-001, US-002, US-004.

**Related:** US-001, US-002, US-004

### PLAN-SPRINT-2 · approved · source: plan:Sprint 2

Sprint 2 goal: enable posting short text thoughts, following members, and profile editing. Capacity 20 points.

Story-to-sprint mapping inferred from the sprint goal text matching story titles.

**Related:** US-007, US-011, US-012, US-006

### PLAN-SPRINT-3 · approved · source: plan:Sprint 3

Sprint 3 goal: add account deletion, the follow-based home feed, and post edit/delete. Capacity 20 points.

Story-to-sprint mapping inferred from the sprint goal text matching story titles.

**Related:** US-003, US-013, US-008, US-009

### PLAN-SPRINT-4 · approved · source: plan:Sprint 4

Sprint 4 goal: ship the explore timeline, likes, replies, and post reporting. Capacity 20 points.

Story-to-sprint mapping inferred from the sprint goal text matching story titles.

**Related:** US-014, US-015, US-016, US-017, US-019

### PLAN-SPRINT-5 · approved · source: plan:Sprint 5

Sprint 5 goal: gate interactions for logged-out visitors, deliver notifications, and the moderation queue with post removal. Capacity 20 points.

Story-to-sprint mapping inferred from the sprint goal text matching story titles.

**Related:** US-010, US-018, US-020, US-021

### PLAN-SPRINT-6 · approved · source: plan:Sprint 6

Sprint 6 goal: give moderators the ability to suspend rule-breaking accounts. Capacity 20 points.

Story-to-sprint mapping inferred from the sprint goal text matching story titles.

**Related:** US-022
<!-- sdlc:auto:end narrative -->
