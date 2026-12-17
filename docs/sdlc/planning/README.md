# Planning

> Maintained by QuorQ AI SDLC. Text between `sdlc:auto` markers is regenerated; anything outside them is yours and is kept.

<!-- sdlc:auto:start narrative -->
### PLAN-EPIC-001 · approved · source: planning:EPIC-001

Email/password registration and sign-in with secure session handling, plus the ability for a member to permanently delete their own account and data.

Assumptions: two roles exist (regular members and admins/moderators); the product is free with no payments, billing, or paid plans in any version; a standard data-protection baseline applies, letting a member delete their account and associated personal data.

**Related:** US-001, US-002, US-003

### PLAN-EPIC-002 · approved · source: planning:EPIC-002

Each member has a public profile (username, display name, short bio, posts) with follower/following counts, visible to anyone including logged-out visitors.

Assumption: auth is email/password; profile fields are username, display name and short bio.

**Related:** US-004, US-005, US-006

### PLAN-EPIC-003 · approved · source: planning:EPIC-003

Members can post short plain-text thoughts, and edit or delete their own posts, with a roughly 500-character limit.

Assumption: posts are plain text with a ~500-character limit; hashtags and mentions are not supported in the first version. Out of scope for this version: image, video and audio posts, and reposting/resharing others' posts.

**Related:** US-007, US-008, US-009

### PLAN-EPIC-004 · approved · source: planning:EPIC-004

All posts, profiles and replies are publicly visible, including to logged-out visitors, who must register to interact.

Visitors can browse without an account but must register to post, follow, like, reply, or report.

**Related:** US-010

### PLAN-EPIC-005 · approved · source: planning:EPIC-005

Members can follow and unfollow other members, driving the personal home feed and follower/following counts.

No additional assumptions given beyond the epic goal.

**Related:** US-011, US-012

### PLAN-EPIC-006 · approved · source: planning:EPIC-006

A signed-in member's home feed shows recent posts from members they follow, in reverse chronological order.

No additional assumptions given beyond the epic goal.

**Related:** US-013

### PLAN-EPIC-007 · approved · source: planning:EPIC-007

A public explore timeline shows recent posts from across the service, available to members and logged-out visitors, for discovery.

Assumption (discovery): confirmed understanding also described user and post search for discovery; dedicated search is out of scope for this version because the suggested search engine was removed from the stack, so discovery in v1 is served by the explore timeline alone.

**Related:** US-014

### PLAN-EPIC-008 · approved · source: planning:EPIC-008

Members can like and unlike posts; each post shows its like count and liking notifies the author.

No additional assumptions given beyond the epic goal.

**Related:** US-015

### PLAN-EPIC-009 · approved · source: planning:EPIC-009

Members can reply to and comment on posts with short plain text; replies are publicly visible and notify the post's author.

No additional assumptions given beyond the epic goal.

**Related:** US-016, US-017

### PLAN-EPIC-010 · approved · source: planning:EPIC-010

Members receive in-app notifications for new followers, likes on their posts, and replies to their posts.

Assumption: in-app notifications only -- no email or SMS notifications in v1.

**Related:** US-018

### PLAN-EPIC-011 · approved · source: planning:EPIC-011

Members can report posts they find inappropriate; admins/moderators review a report queue and can remove posts or suspend accounts.

Assumption: two roles -- regular members and admins/moderators. A suspended account cannot sign in or post until the suspension is lifted.

**Related:** US-019, US-020, US-021, US-022

### PLAN-SPRINT-1 · approved · source: planning:Sprint 1

Stand up authentication (register, sign-in/out) and public profile viewing.

Capacity: 20 points.

**Related:** EPIC-001, EPIC-002

### PLAN-SPRINT-2 · approved · source: planning:Sprint 2

Enable posting short text thoughts, following members, and profile editing.

Capacity: 20 points.

**Related:** EPIC-003, EPIC-005, EPIC-002

### PLAN-SPRINT-3 · approved · source: planning:Sprint 3

Add account deletion, the follow-based home feed, and post edit/delete.

Capacity: 20 points.

**Related:** EPIC-001, EPIC-006, EPIC-003

### PLAN-SPRINT-4 · approved · source: planning:Sprint 4

Ship the explore timeline, likes, replies, and post reporting.

Capacity: 20 points.

**Related:** EPIC-007, EPIC-008, EPIC-009, EPIC-011

### PLAN-SPRINT-5 · approved · source: planning:Sprint 5

Gate interactions for logged-out visitors, deliver notifications, and the moderation queue with post removal.

Capacity: 20 points.

**Related:** EPIC-004, EPIC-010, EPIC-011

### PLAN-SPRINT-6 · approved · source: planning:Sprint 6

Give moderators the ability to suspend rule-breaking accounts.

Capacity: 20 points.

**Related:** EPIC-011
<!-- sdlc:auto:end narrative -->
