# Data Model

<!-- sdlc:auto:start entities -->
### users

| Field | Type | PK | FK | Nullable |
|---|---|---|---|---|
| id | uuid | True | — | False |
| email | varchar(320) unique citext | False | — | False |
| username | varchar(30) unique | False | — | False |
| display_name | varchar(80) | False | — | False |
| bio | varchar(300) | False | — | True |
| password_hash | varchar(255) | False | — | False |
| role | varchar(20) default 'member' | False | — | False |
| status | varchar(20) default 'active' | False | — | False |
| created_at | timestamptz | False | — | False |
| deleted_at | timestamptz | False | — | True |

### sessions

| Field | Type | PK | FK | Nullable |
|---|---|---|---|---|
| id | uuid | True | — | False |
| user_id | uuid | False | users.id | False |
| token_hash | varchar(255) unique | False | — | False |
| created_at | timestamptz | False | — | False |
| last_active_at | timestamptz | False | — | False |
| expires_at | timestamptz | False | — | False |
| revoked_at | timestamptz | False | — | True |

### posts

| Field | Type | PK | FK | Nullable |
|---|---|---|---|---|
| id | uuid | True | — | False |
| author_id | uuid | False | users.id | False |
| content | varchar(500) | False | — | False |
| is_edited | boolean default false | False | — | False |
| created_at | timestamptz | False | — | False |
| updated_at | timestamptz | False | — | True |
| removed_at | timestamptz | False | — | True |

### replies

| Field | Type | PK | FK | Nullable |
|---|---|---|---|---|
| id | uuid | True | — | False |
| post_id | uuid | False | posts.id | False |
| author_id | uuid | False | users.id | False |
| content | varchar(500) | False | — | False |
| created_at | timestamptz | False | — | False |
| removed_at | timestamptz | False | — | True |

### likes

| Field | Type | PK | FK | Nullable |
|---|---|---|---|---|
| id | uuid | True | — | False |
| post_id | uuid | False | posts.id | False |
| user_id | uuid | False | users.id | False |
| created_at | timestamptz | False | — | False |

### follows

| Field | Type | PK | FK | Nullable |
|---|---|---|---|---|
| id | uuid | True | — | False |
| follower_id | uuid | False | users.id | False |
| followee_id | uuid | False | users.id | False |
| created_at | timestamptz | False | — | False |

### reports

| Field | Type | PK | FK | Nullable |
|---|---|---|---|---|
| id | uuid | True | — | False |
| post_id | uuid | False | posts.id | False |
| reporter_id | uuid | False | users.id | False |
| reason | varchar(500) | False | — | True |
| status | varchar(20) default 'open' | False | — | False |
| created_at | timestamptz | False | — | False |
| resolved_at | timestamptz | False | — | True |

### notifications

| Field | Type | PK | FK | Nullable |
|---|---|---|---|---|
| id | uuid | True | — | False |
| recipient_id | uuid | False | users.id | False |
| actor_id | uuid | False | users.id | True |
| type | varchar(20) | False | — | False |
| post_id | uuid | False | posts.id | True |
| read_at | timestamptz | False | — | True |
| created_at | timestamptz | False | — | False |
<!-- sdlc:auto:end entities -->

<!-- sdlc:auto:start relationships -->
| Source | Target | Type |
|---|---|---|
| users | sessions | one-to-many |
| users | posts | one-to-many |
| posts | replies | one-to-many |
| users | replies | one-to-many |
| posts | likes | one-to-many |
| users | likes | one-to-many |
| users | follows | one-to-many |
| posts | reports | one-to-many |
| users | reports | one-to-many |
| users | notifications | one-to-many |
<!-- sdlc:auto:end relationships -->

<!-- sdlc:auto:start er-diagram -->
```mermaid
erDiagram
  users {
    uuid id PK
    varchar_320__unique_citext email
    varchar_30__unique username
    varchar_80_ display_name
    varchar_300_ bio
    varchar_255_ password_hash
    varchar_20__default__member_ role
    varchar_20__default__active_ status
    timestamptz created_at
    timestamptz deleted_at
  }
  sessions {
    uuid id PK
    uuid user_id FK
    varchar_255__unique token_hash
    timestamptz created_at
    timestamptz last_active_at
    timestamptz expires_at
    timestamptz revoked_at
  }
  posts {
    uuid id PK
    uuid author_id FK
    varchar_500_ content
    boolean_default_false is_edited
    timestamptz created_at
    timestamptz updated_at
    timestamptz removed_at
  }
  replies {
    uuid id PK
    uuid post_id FK
    uuid author_id FK
    varchar_500_ content
    timestamptz created_at
    timestamptz removed_at
  }
  likes {
    uuid id PK
    uuid post_id FK
    uuid user_id FK
    timestamptz created_at
  }
  follows {
    uuid id PK
    uuid follower_id FK
    uuid followee_id FK
    timestamptz created_at
  }
  reports {
    uuid id PK
    uuid post_id FK
    uuid reporter_id FK
    varchar_500_ reason
    varchar_20__default__open_ status
    timestamptz created_at
    timestamptz resolved_at
  }
  notifications {
    uuid id PK
    uuid recipient_id FK
    uuid actor_id FK
    varchar_20_ type
    uuid post_id FK
    timestamptz read_at
    timestamptz created_at
  }
  users ||--o{ sessions : "one-to-many"
  users ||--o{ posts : "one-to-many"
  posts ||--o{ replies : "one-to-many"
  users ||--o{ replies : "one-to-many"
  posts ||--o{ likes : "one-to-many"
  users ||--o{ likes : "one-to-many"
  users ||--o{ follows : "one-to-many"
  posts ||--o{ reports : "one-to-many"
  users ||--o{ reports : "one-to-many"
  users ||--o{ notifications : "one-to-many"
```
<!-- sdlc:auto:end er-diagram -->
