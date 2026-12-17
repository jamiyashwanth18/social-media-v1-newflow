# Product Requirements

> Maintained by QuorQ AI SDLC. Text between `sdlc:auto` markers is regenerated; anything outside them is yours and is kept.

<!-- sdlc:auto:start narrative -->
## Summary

### REQ-STACK · approved · source: requirements:technology-stack

Product owner approved an exact stack: FastAPI backend, PostgreSQL database, React frontend, all hosted on AWS. Teams must design against these exactly, no substitutions.

- Backend: FastAPI 0.115 - serves the small action set (sign up, post, follow, like, reply, report, moderate) over a JSON API to React; auto API docs; handles low-thousands traffic with room to scale.
- Cloud: AWS - runs the FastAPI backend, PostgreSQL (via managed RDS) and the React site in one place; pay-as-you-go, managed backups/ops for a small team.
- Database: PostgreSQL 16 - relational data (users, posts, follows, likes, replies, reports); supports follow-based feed, follower/like counts, moderation queue via SQL, and clean account/data deletion.
- Frontend: React 19 - handles dynamic feeds/likes/replies/notifications; pairs with server-rendered/pre-rendered public pages since posts must be visible to logged-out visitors and findable; easiest stack to hire for.

### REQ-SERVICES · approved · source: requirements:capabilities-in-scope

The service lets people register, post short text, follow each other, and interact via likes/replies, with public read access, discovery, and basic moderation -- all at v1 scope.

Capabilities in scope: Email/password registration and sign-in; post short text thoughts; edit/delete own posts; public member profile (username, display name, short bio); public read access for logged-out visitors; follow/unfollow; follow-based personal home feed; public explore timeline of recent posts; like posts; reply/comment on posts; user and post search; follower/following counts on profiles; delete own account and data; ~500-character post limit; no hashtags or mentions in v1.

### REQ-SCOPE · approved · source: requirements:out-of-scope

V1 explicitly excludes media posts, resharing, and two previously-suggested infrastructure pieces (search engine, cache) that were removed from the approved stack.

Out of scope -- do not design or build: image, video, and audio posts; reposting/resharing others' posts; search (the suggested Meilisearch was removed from the stack); cache (the suggested Redis was removed from the stack). Note: user and post search is listed as an in-scope capability but the dedicated search engine was removed from the stack -- discovery in v1 is served by the explore timeline only (see architecture).

**Related:** REQ-SERVICES

### REQ-ACCOUNTS · approved · source: requirements:functional:sign-in-and-accounts

Covers account creation, sign-in/out, and self-service account deletion, including the validation and session-ending behaviors each must satisfy.

- Register with email and password: unique email, unique username, display name, short bio, password; rejected with clear message if email/username taken, required field blank, or password too weak.
- Sign in and sign out: member signs in with email/password, lands on home feed; sign-out ends session and blocks member-only pages until re-authenticated.
- Delete my account and data: signed-in member permanently deletes account from settings after confirming; removes/anonymises profile, posts, replies, likes, follow relationships; ends active sessions; cancelling leaves everything unchanged; sign-in with old credentials fails afterward.

**Related:** REQ-NFR-001, REQ-NFR-002, REQ-NFR-003, REQ-NFR-004, REQ-NFR-005, REQ-NFR-007

### REQ-PROFILES · approved · source: requirements:functional:member-profiles

Defines the public profile page content, the follower/following counts shown there, and the member's ability to edit their own display name and bio.

- View a public profile: anyone (including logged-out visitors) can open a member's profile and see username, display name, short bio, and their posts without signing in.
- Follower and following counts: profile shows follower count and following count, updated on reload after follows/unfollows.
- Edit my profile details: signed-in member updates display name and bio; changes appear on public profile; a bio over the allowed length is rejected with a message.

### REQ-POSTS · approved · source: requirements:functional:posts

Defines publishing, editing, and deleting a short plain-text post, including the character limit and empty-post rejection.

- Post a short text thought: signed-in member publishes plain text up to roughly 500 characters; appears on profile with creation time; empty posts and over-limit posts rejected with a message.
- Edit my own post: member edits own post text within the limit; post shows updated text and is marked edited; cannot edit others' posts.
- Delete my own post: member deletes own post after confirming; it no longer appears on profile, feeds, or explore timeline; cannot delete others' posts.

### REQ-FOLLOWING · approved · source: requirements:functional:following

Defines following and unfollowing another member and the resulting effects on follower counts and the home feed.

- Follow another member: signed-in member follows another; followee's follower count +1; followee's future posts appear in follower's home feed; cannot follow own profile.
- Unfollow a member: signed-in member unfollows someone they follow; follower count -1; posts stop appearing in home feed.

### REQ-FEEDS · approved · source: requirements:functional:feeds-and-discovery

Defines public read access for logged-out visitors, the follow-based home feed, and the public explore timeline, both paginated at 20 posts per page.

- Read posts without an account: logged-out visitor reads posts, replies, profiles, explore timeline without signing in; attempting to like/reply/follow/report prompts sign-in or registration.
- Follow-based home feed: signed-in member sees recent posts from followed members, newest first, 20 per page with next-page loading; empty-state message suggests exploring/following when nothing to show.
- Public explore timeline: members and visitors browse recent posts across the service, newest first, 20 per page with next-page loading, regardless of who they follow.

**Related:** REQ-SCOPE

### REQ-LIKES-REPLIES · approved · source: requirements:functional:likes-and-replies

Defines liking/unliking a post (idempotent per user) and adding or deleting a short plain-text reply to a post.

- Like and unlike a post: signed-in member likes a post (count +1, shows as liked) and can remove the like (count -1); liking the same post twice only counts once.
- Reply to a post: signed-in member adds a plain-text reply within the character limit; appears under the post with username and creation time; empty or over-limit replies rejected with a message.
- Delete my own reply: member deletes own reply after confirming; no longer appears under the post; cannot delete others' replies.

### REQ-NOTIFICATIONS · approved · source: requirements:functional:notifications

Defines in-app notifications for follows, likes, and replies, and the read/unread behavior when a member views them.

In-app activity notifications: member is notified in-app when someone follows them, likes their post, or replies to their post, identifying the actor, the action, and the relevant post. Viewing notifications marks them read and updates the unread count.

### REQ-MODERATION · approved · source: requirements:functional:reporting-and-moderation

Defines reporting a post, the admin/moderator-only report queue, removing a reported post, and suspending an account.

- Report a post: signed-in member reports a post with optional reason; recorded and queued; confirmation shown; reporting the same post again does not duplicate the queue entry.
- Review the moderation queue: admin/moderator views reported posts with content, reporter, and reason; regular members cannot access it.
- Remove a reported post: admin/moderator removes a reported post; it disappears from profiles, feeds, and explore timeline; related report marked resolved.
- Suspend an account: admin/moderator suspends a member; ends their active sessions and blocks sign-in/posting until lifted; a suspended member attempting sign-in is refused with a suspension message.

**Related:** REQ-NFR-006

### REQ-NFR-001 · approved · source: requirements:nfr:NFR-001

Security: member passwords must be stored only as a hash, never in plain text.

No one can read a member's actual password from stored data; applies to the registration and credential-storage flow.

**Related:** REQ-ACCOUNTS

### REQ-NFR-002 · approved · source: requirements:nfr:NFR-002

Security: registration enforces a minimum password strength rule.

A password that does not meet the minimum strength rule is rejected at registration, and the member is told which field needs correcting.

**Related:** REQ-ACCOUNTS

### REQ-NFR-003 · approved · source: requirements:nfr:NFR-003

Security: sessions expire after a configured idle period.

An active session becomes invalid once idle beyond the configured expiry period; the member must sign in again to continue.

**Related:** REQ-ACCOUNTS

### REQ-NFR-004 · approved · source: requirements:nfr:NFR-004

Security: sign-out, account deletion, and suspension all end the member's active sessions.

After sign-out, deletion, or suspension, member-only pages can no longer be reached without signing in again.

**Related:** REQ-ACCOUNTS, REQ-MODERATION

### REQ-NFR-005 · approved · source: requirements:nfr:NFR-005

Security: failed sign-in shows a generic error that does not reveal which field was wrong.

When sign-in fails, the member sees a generic invalid-credentials message that does not disclose whether the email or the password was incorrect.

**Related:** REQ-ACCOUNTS

### REQ-NFR-006 · approved · source: requirements:nfr:NFR-006

Security: owner-only edit/delete on posts and replies, and role-based access control for moderation actions.

Members can edit or delete only their own posts and replies. Only admins or moderators can open the moderation queue, remove reported posts, and suspend accounts; regular members attempting these are refused.

**Related:** REQ-POSTS, REQ-LIKES-REPLIES, REQ-MODERATION

### REQ-NFR-007 · approved · source: requirements:nfr:NFR-007

Privacy: account deletion removes or anonymises the member's personal data.

On confirmed account deletion, the account, profile, posts, replies, likes, and follow relationships are removed or anonymised, and signing in with the old credentials afterward fails.

**Related:** REQ-ACCOUNTS

### REQ-NFR-008 · approved · source: requirements:nfr:NFR-008

Compliance: the service applies a standard data-protection baseline, collecting only email and user-generated content as personal data.

The service collects only email and user-generated content as personal data and applies a standard data-protection baseline, including letting members delete their account and associated personal data. No specific named regulation (e.g. GDPR/HIPAA) was given in the input -- this is a general baseline, for a human to confirm against applicable law.

**Related:** REQ-ACCOUNTS
<!-- sdlc:auto:end narrative -->

<!-- sdlc:auto:start summary -->
**Requirements version:** v1  
**Delivery scope:** lightweight  
**Approved:** 2026-12-08

**Capabilities in scope:** Email/password member registration and sign-in, Post short text thoughts, Edit and delete your own posts, Public member profile with username, display name and short bio, Public read access for logged-out visitors, Follow and unfollow other users, Follow-based personal home feed, Public explore timeline of recent posts, Like posts, Reply and comment on posts, User and post search, Follower and following counts on profiles, Delete your own account and data, Roughly 500-character limit on text posts, No hashtags or mentions in the first version

**Approved technology stack:**

| Layer | Choice | Rationale |
|---|---|---|
| backend | FastAPI | The app is a straightforward set of actions -- sign up, post, follow, like, reply, report, moderate -- served over a web API to your React screens. FastAPI is quick to build these endpoints, gives you automatic API documentation your frontend can work against, and comfortably handles the low-thousands traffic you expect while leaving room to scale. |
| cloud | AWS | AWS runs the whole stack in one place -- the FastAPI backend, PostgreSQL (via managed RDS), and the React site -- with pay-as-you-go pricing that stays low at your early scale and room to grow if the product takes off. Its managed database and backups reduce the operations work for a free product with a small team. |
| database | PostgreSQL | Everything here is structured and highly related -- users, posts, follows, likes, replies, reports -- which is exactly what a relational database is for. Building a follow-based home feed, counting followers/likes, and running the moderation report queue are all natural SQL queries. It also supports deleting a user's account and all their data cleanly, which your privacy baseline requires. |
| frontend | React | Your product is a read-heavy public website with interactive feeds, likes, replies and live in-app notifications. React handles these dynamic, frequently-updating screens well, and because all posts must be visible to logged-out visitors and findable in search, it pairs cleanly with server-rendered or pre-rendered public pages. It's also the easiest stack to hire for as you grow past the first few thousand users. |
<!-- sdlc:auto:end summary -->

<!-- sdlc:auto:start epics -->
## EPIC-001: Member Accounts and Authentication

Email/password registration and sign-in for members, secure session handling stated as checkable outcomes, and the ability for a member to permanently delete their own account and data. Assumption: two roles exist -- regular members and admins/moderators. Assumption: the product is free with no payments, billing, or paid plans in any version. Assumption: standard data-protection baseline applies; a member can delete their account and associated personal data.

### US-001: Register with email and password

**Priority:** critical

> As a visitor, I want to create an account using my email, a password, a username, a display name and a short bio, so that I can become a member and start posting and following others.

| ID | Given | When | Then |
|---|---|---|---|
| AC-001 | I am a logged-out visitor on the registration page | I submit a unique email, a unique username, a display name, a short bio and a valid password | my account is created, my password is stored only as a hash (never in plain text), and I am signed in |
| AC-002 | I am on the registration page | I submit an email or username that is already registered | registration is rejected and I see a message telling me the email or username is already in use |
| AC-003 | I am on the registration page | I submit a password that does not meet the minimum strength rule or leave a required field blank | registration is rejected and I see which field needs correcting |

### US-002: Sign in and sign out

**Priority:** critical

> As a registered member, I want to sign in with my email and password and sign out when finished, so that I can access my account securely and end my session when I choose.

| ID | Given | When | Then |
|---|---|---|---|
| AC-004 | I am a registered member with a verified set of credentials | I submit my correct email and password | I am signed in and taken to my home feed |
| AC-005 | I am on the sign-in page | I submit an incorrect email or password | I am not signed in and I see a generic invalid-credentials message that does not reveal which field was wrong |
| AC-006 | I am signed in | I choose to sign out | my session ends and I can no longer access member-only pages without signing in again |
| AC-007 | I have an active session | my session has been idle beyond the configured expiry period | my session is no longer valid and I must sign in again to continue |

### US-003: Delete my own account and data

**Priority:** high

> As a registered member, I want to permanently delete my account and the personal data associated with it, so that I can leave the service and have my data removed.

| ID | Given | When | Then |
|---|---|---|---|
| AC-008 | I am signed in and on my account settings | I request account deletion and confirm the action | my account, profile, posts, replies, likes and follow relationships are removed or anonymised and my active sessions are ended |
| AC-009 | I have deleted my account | I try to sign in with the old credentials | sign-in fails because the account no longer exists |
| AC-010 | I am asked to confirm deletion | I cancel instead of confirming | my account and data remain unchanged |

## EPIC-002: Public Member Profiles

Each member has a public profile showing username, display name, short bio and their posts, along with follower and following counts. Profiles are visible to anyone, including logged-out visitors. Assumption: auth is email/password; profile fields are username, display name and short bio.

### US-004: View a public member profile

**Priority:** high

> As a visitor or member, I want to view any member's public profile with their username, display name, bio and posts, so that I can learn about a person and read what they have shared.

| ID | Given | When | Then |
|---|---|---|---|
| AC-011 | a member with a public profile exists | I open that member's profile | I see their username, display name, short bio and a list of their posts |
| AC-012 | I am a logged-out visitor | I open a member's profile | I can see the same public profile information without signing in |

### US-005: See follower and following counts on a profile

**Priority:** medium

> As a visitor or member, I want to see how many followers a member has and how many people they follow, so that I can gauge their reach and connections.

| ID | Given | When | Then |
|---|---|---|---|
| AC-013 | a member is followed by three other members and follows two members | I open their profile | the profile shows a follower count of 3 and a following count of 2 |
| AC-014 | I view a profile and a follow or unfollow then changes those relationships | I reload the profile | the follower and following counts reflect the updated numbers |

### US-006: Edit my own profile details

**Priority:** medium

> As a registered member, I want to edit my display name and short bio, so that I can keep my public profile up to date.

| ID | Given | When | Then |
|---|---|---|---|
| AC-015 | I am signed in and on my own profile settings | I update my display name or bio and save | my public profile shows the updated details |
| AC-016 | I am editing my bio | I enter text longer than the allowed bio length | the change is rejected and I am told the bio is too long |

## EPIC-003: Posting Text Thoughts

Members can post short plain-text thoughts, and edit or delete their own posts. Posts have a roughly 500-character limit. Assumption: posts are plain text with a ~500-character limit; hashtags and mentions are not supported in the first version. Out of scope for this version: image, video and audio posts, and reposting/resharing others' posts.

### US-007: Post a short text thought

**Priority:** critical

> As a registered member, I want to publish a short plain-text thought, so that I can share what I am thinking with others.

| ID | Given | When | Then |
|---|---|---|---|
| AC-017 | I am signed in and composing a post | I enter plain text within the character limit and submit | the post is published, is visible on my profile, and shows the time it was created |
| AC-018 | I am composing a post | I enter text longer than roughly 500 characters | I am prevented from submitting and shown that I have exceeded the character limit |
| AC-019 | I am composing a post | I try to submit an empty post | submission is rejected and I am prompted to enter some text |

### US-008: Edit my own post

**Priority:** high

> As a registered member, I want to edit the text of a post I created, so that I can fix mistakes after posting.

| ID | Given | When | Then |
|---|---|---|---|
| AC-020 | I am signed in and viewing a post I created | I edit its text within the character limit and save | the post displays the updated text and is marked as edited |
| AC-021 | I am signed in | I attempt to edit a post created by another member | I am not permitted to edit it |

### US-009: Delete my own post

**Priority:** high

> As a registered member, I want to delete a post I created, so that I can remove content I no longer want shared.

| ID | Given | When | Then |
|---|---|---|---|
| AC-022 | I am signed in and viewing a post I created | I delete it and confirm | the post no longer appears on my profile, in feeds, or in the explore timeline |
| AC-023 | I am signed in | I attempt to delete a post created by another member | I am not permitted to delete it |

## EPIC-004: Public Read Access

All posts, profiles and replies are publicly visible, including to logged-out visitors. Visitors can browse without an account but must register to interact (post, follow, like, reply, report).

### US-010: Read posts without an account

**Priority:** high

> As a logged-out visitor, I want to read posts, replies and the explore timeline without signing in, so that I can explore the content before deciding to join.

| ID | Given | When | Then |
|---|---|---|---|
| AC-024 | I am a logged-out visitor | I open a post, a profile or the explore timeline | I can read the posts and replies without being asked to sign in |
| AC-025 | I am a logged-out visitor viewing a post | I try to like, reply, follow or report | I am prompted to sign in or register before I can perform the action |

## EPIC-005: Following Other Members

Members can follow and unfollow other members. Follow relationships drive the personal home feed and the follower/following counts shown on profiles.

### US-011: Follow another member

**Priority:** high

> As a registered member, I want to follow another member, so that their posts appear in my home feed.

| ID | Given | When | Then |
|---|---|---|---|
| AC-026 | I am signed in and viewing another member's profile that I do not yet follow | I choose to follow them | I am now following them, their follower count increases by one, and their future posts appear in my home feed |
| AC-027 | I am signed in | I attempt to follow my own profile | the action is not available |

### US-012: Unfollow a member

**Priority:** medium

> As a registered member, I want to unfollow a member I currently follow, so that their posts no longer appear in my home feed.

| ID | Given | When | Then |
|---|---|---|---|
| AC-028 | I am signed in and currently following a member | I choose to unfollow them | I am no longer following them, their follower count decreases by one, and their posts stop appearing in my home feed |

## EPIC-006: Personal Home Feed

A signed-in member's home feed shows recent posts from the members they follow, in reverse chronological order.

### US-013: View my follow-based home feed

**Priority:** critical

> As a registered member, I want to see a home feed of recent posts from the members I follow, so that I can keep up with the people I care about.

| ID | Given | When | Then |
|---|---|---|---|
| AC-029 | I am signed in and follow one or more members who have posted | I open my home feed | I see their posts ordered with the most recent first |
| AC-030 | I am signed in and follow nobody, or those I follow have no posts | I open my home feed | I see an empty-state message suggesting I explore or follow people |
| AC-031 | I am viewing my home feed with more than 20 posts available | the feed loads | it shows 20 posts per page with a way to load the next page |

## EPIC-007: Public Explore Timeline

A public explore timeline shows recent posts from across the service, available to members and logged-out visitors, to help people discover content and others. Assumption (discovery): the confirmed understanding also described user and post search for discovery; dedicated search is out of scope for this version because the suggested search engine was removed from the stack, so discovery in v1 is served by the explore timeline alone.

### US-014: Browse recent posts in the explore timeline

**Priority:** high

> As a visitor or member, I want to browse a public timeline of recent posts from across the service, so that I can discover content and people beyond those I already follow.

| ID | Given | When | Then |
|---|---|---|---|
| AC-032 | posts exist across the service | I open the explore timeline | I see recent public posts ordered with the most recent first, regardless of who I follow |
| AC-033 | I am a logged-out visitor | I open the explore timeline | I can browse recent posts without signing in |
| AC-034 | the explore timeline has more than 20 posts available | it loads | it shows 20 posts per page with a way to load the next page |

## EPIC-008: Liking Posts

Members can like and unlike posts. Each post shows its like count, and liking a post notifies the post's author.

### US-015: Like and unlike a post

**Priority:** medium

> As a registered member, I want to like a post and remove my like, so that I can show appreciation for content.

| ID | Given | When | Then |
|---|---|---|---|
| AC-035 | I am signed in and viewing a post I have not liked | I like it | the post's like count increases by one and the post shows that I have liked it |
| AC-036 | I am signed in and viewing a post I have already liked | I remove my like | the post's like count decreases by one and the post no longer shows as liked by me |
| AC-037 | I am signed in | I like the same post twice | my like is only counted once |

## EPIC-009: Replying and Commenting on Posts

Members can reply to and comment on posts with short plain text. Replies are publicly visible and replying notifies the original post's author.

### US-016: Reply to a post

**Priority:** high

> As a registered member, I want to reply to a post with short plain text, so that I can respond to and discuss what others share.

| ID | Given | When | Then |
|---|---|---|---|
| AC-038 | I am signed in and viewing a post | I submit a plain-text reply within the character limit | my reply appears under the post and shows my username and the time it was created |
| AC-039 | I am composing a reply | I try to submit an empty reply or one over the character limit | submission is rejected and I am told what to correct |

### US-017: Delete my own reply

**Priority:** medium

> As a registered member, I want to delete a reply I wrote, so that I can remove a comment I no longer want shown.

| ID | Given | When | Then |
|---|---|---|---|
| AC-040 | I am signed in and viewing a reply I created | I delete it and confirm | the reply no longer appears under the post |
| AC-041 | I am signed in | I attempt to delete another member's reply | I am not permitted to delete it |

## EPIC-010: In-App Notifications

Members receive in-app notifications for new followers, likes on their posts, and replies to their posts. Assumption: in-app notifications only -- no email or SMS notifications in v1.

### US-018: Receive in-app notifications for social activity

**Priority:** medium

> As a registered member, I want to get in-app notifications when someone follows me, likes my post, or replies to my post, so that I stay aware of activity involving me.

| ID | Given | When | Then |
|---|---|---|---|
| AC-042 | I am a member and another member follows me | I open my notifications | I see a notification that the member started following me |
| AC-043 | another member likes one of my posts or replies to it | I open my notifications | I see a notification identifying the member, the action, and the relevant post |
| AC-044 | I have unread notifications | I view them | they are marked as read and the unread indicator reflects the updated count |

## EPIC-011: Reporting and Moderation

Members can report posts they find inappropriate. Admins/moderators review a report queue and can remove posts or suspend accounts. Assumption: two roles -- regular members and admins/moderators. A suspended account cannot sign in or post until the suspension is lifted.

### US-019: Report a post

**Priority:** high

> As a registered member, I want to report a post that I believe breaks the rules, so that moderators can review and act on it.

| ID | Given | When | Then |
|---|---|---|---|
| AC-045 | I am signed in and viewing a post | I report it and optionally give a reason | the report is recorded and added to the moderation queue, and I see confirmation it was submitted |
| AC-046 | I have already reported a post | I report the same post again | my report is not duplicated in the queue |

### US-020: Review the moderation report queue

**Priority:** high

> As a admin or moderator, I want to view a queue of reported posts with their details, so that I can decide what action to take.

| ID | Given | When | Then |
|---|---|---|---|
| AC-047 | I am signed in as an admin/moderator | I open the moderation queue | I see reported posts with the reported content, who reported it, and any reason given |
| AC-048 | I am signed in as a regular member | I try to open the moderation queue | I am not permitted to access it |

### US-021: Remove a reported post

**Priority:** high

> As a admin or moderator, I want to remove a post that breaks the rules, so that inappropriate content is taken down.

| ID | Given | When | Then |
|---|---|---|---|
| AC-049 | I am an admin/moderator reviewing a reported post | I remove the post | the post no longer appears on profiles, feeds, the explore timeline or search results, and the related report is marked resolved |

### US-022: Suspend an account

**Priority:** high

> As a admin or moderator, I want to suspend a member's account, so that a rule-breaking member cannot keep posting.

| ID | Given | When | Then |
|---|---|---|---|
| AC-050 | I am an admin/moderator reviewing a report about a member | I suspend that member's account | the member's active sessions end and they cannot sign in or post until the suspension is lifted |
| AC-051 | an account has been suspended | that member attempts to sign in | sign-in is refused with a message that the account is suspended |
<!-- sdlc:auto:end epics -->
