# Developer Guide

> Maintained by QuorQ AI SDLC. Text between `sdlc:auto` markers is regenerated; anything outside them is yours and is kept.

<!-- sdlc:auto:start status -->
_Up to date._
<!-- sdlc:auto:end status -->

<!-- sdlc:auto:start source -->
Generated from commit `3a20d37` · model `claude-sonnet-5`
<!-- sdlc:auto:end source -->

<!-- sdlc:auto:start overview -->
Social media - v1 is a generated two-part application: a FastAPI backend (Python, SQLAlchemy, Alembic migrations, PostgreSQL in production / SQLite by default locally) implementing auth, user profiles, posts, follows and a home feed; and a React 19 + Vite single-page frontend built from an approved design, using an openapi-fetch client generated from the backend's OpenAPI schema. The frontend currently renders from seeded sample data rather than being fully wired to the live API. Both halves are deployed together: the backend as a Docker image, the frontend as a static build to AWS Amplify, via a GitHub Actions OIDC workflow.
<!-- sdlc:auto:end overview -->

<!-- sdlc:auto:start prerequisites -->
- Node.js (for the Vite/React frontend tooling in frontend/package.json)
- Python 3.12 (matches backend/Dockerfile)
- pip
- Docker and Docker Compose (optional, for a local PostgreSQL via docker-compose.yml)
- PostgreSQL 16 (required for the backend test suite per TESTING.md; the app itself defaults to SQLite)
<!-- sdlc:auto:end prerequisites -->

<!-- sdlc:auto:start setup -->
1. Clone the repository
2. Backend: cd backend && pip install -r requirements.txt
3. (Optional) start a local PostgreSQL with: docker compose up -d db (from repo root), then set DATABASE_URL to point at it; otherwise the backend defaults to sqlite:///./app.db with no extra setup
4. Start the backend: uvicorn app.main:app --reload (from backend/). On startup it runs Alembic migrations automatically and seeds initial users via app/seed.py
5. Frontend: cd frontend && npm install
6. Start the frontend: npm run dev
7. The frontend defaults to calling http://localhost:8000 (see frontend/src/lib/api.ts); set VITE_API_BASE_URL if the backend runs elsewhere
<!-- sdlc:auto:end setup -->

<!-- sdlc:auto:start run -->
| Name | Command | Description |
|---|---|---|
| backend dev server | `cd backend && uvicorn app.main:app --reload` | Runs the FastAPI app, applying Alembic migrations and seeding users on startup |
| frontend dev server | `cd frontend && npm run dev` | Starts the Vite dev server for the React SPA |
| frontend build | `cd frontend && npm run build` | Bundles the frontend for deployment (does not typecheck) |
| frontend preview | `cd frontend && npm run preview` | Serves the production build locally |
| regenerate API client | `cd frontend && npm run gen:api` | Exports the backend's OpenAPI schema and regenerates the typed frontend client in src/api/ |
| local postgres | `docker compose up -d db` | Starts a local PostgreSQL 16 container defined in docker-compose.yml |
<!-- sdlc:auto:end run -->

<!-- sdlc:auto:start structure -->
| Path | Purpose |
|---|---|
| `backend/` | FastAPI service: app code, Alembic migrations, tests, Dockerfile |
| `backend/app/` | Application code: main.py entrypoint, models, schemas, auth, database, errors, routers/ |
| `backend/app/routers/` | One router per feature area: auth, session, account, users, posts, feed |
| `backend/alembic/` | Database migration scripts and Alembic environment |
| `backend/tests/` | Pytest unit and integration tests, plus shared fixtures/helpers |
| `backend/scripts/` | Utility scripts: exporting the OpenAPI schema and a smoke test |
| `frontend/` | React + Vite SPA: source, tests, Playwright e2e specs, build config |
| `frontend/src/` | Application source: screens, blocks, api client, lib utilities |
| `frontend/src/screens/` | One module per approved screen (SignIn, Feed, Profile, PostDetail, Notifications, ModerationQueue) |
| `frontend/src/api/` | Generated OpenAPI client (client.ts, schema.ts, openapi.json) used for all backend calls |
| `frontend/src/lib/` | Shared utilities: API base URL/session token handling, brand tokens, icons, navigation, UI primitives |
| `frontend/e2e/` | Playwright acceptance tests |
| `.github/workflows/` | CI/CD: deploy.yml builds the backend image, pushes to ECR, and deploys the frontend build to AWS Amplify |
| `.devcontainer/` | VS Code devcontainer configuration |
| `.quorq/` | Quorq platform metadata (handoff/project-start records) |
<!-- sdlc:auto:end structure -->

<!-- sdlc:auto:start conventions -->
- Pydantic schemas inherit ApiModel (app/api_model.py), exposing camelCase JSON over snake_case Python fields
- One FastAPI router per feature/component, each with its own URL prefix (e.g. /auth, /account, /posts, /users, /feed)
- Domain errors are raised as typed exception objects defined in app/errors.py and referenced in route 'responses' for OpenAPI documentation
- SQLAlchemy 2.0 declarative models use typed Mapped[...] columns with string UUID primary keys
- Soft deletion pattern: posts are marked with removed_at rather than hard-deleted, and queries filter on removed_at.is_(None)
- Database schema changes go through Alembic migrations only; the app never uses create_all
- Frontend screens live one-per-file under src/screens/, built against the shared component/icon vocabulary in src/lib/ui.tsx and src/lib/icons.tsx and the brand tokens in src/lib/brand.ts/index.css
- All frontend-to-backend calls go through the generated client in src/api/client.ts, never raw fetch
- Session token is stored in localStorage and sent as a bearer token on every API call (src/lib/api.ts)
<!-- sdlc:auto:end conventions -->

<!-- sdlc:auto:start testing -->
| Name | Command | Description |
|---|---|---|
| backend tests | `cd backend && pytest` | Runs unit and integration tests; per TESTING.md requires PostgreSQL rather than the default SQLite |
| backend lint | `cd backend && ruff check .` | Lints the backend code with Ruff |
| backend format check | `cd backend && ruff format .` | Formats backend code with Ruff |
| frontend unit tests | `cd frontend && npm test` | Runs Vitest component tests under src/ |
| frontend lint | `cd frontend && npm run lint` | Runs ESLint over the frontend app |
| frontend typecheck | `cd frontend && npm run typecheck` | Runs tsc --noEmit (not run by npm run build) |
| frontend e2e | `cd frontend && npm run test:e2e` | Runs Playwright acceptance tests; run npm run test:e2e:install first to fetch the Chromium browser |
<!-- sdlc:auto:end testing -->

<!-- sdlc:auto:start troubleshooting -->
| Problem | Solution |
|---|---|
| Backend fails to start with an error about alembic.ini being missing | Ensure alembic.ini and the alembic/ directory are present beside backend/app/ (they are copied into the Docker image by backend/Dockerfile); restore them from the repository if deleted |
| Frontend cannot reach the backend / CORS errors in the browser console | Set ALLOWED_ORIGINS on the backend to include the frontend's origin, or run the frontend against the default dev origins (http://localhost:5173 / http://127.0.0.1:5173), which are already allowed |
| npm run build succeeds but the app breaks at runtime due to type errors | Run npm run typecheck (tsc --noEmit) separately, since npm run build does not typecheck |
| npm run test:e2e fails because no browser is installed | Run npm run test:e2e:install to fetch Chromium before running the Playwright suite |
| pytest fails or behaves unexpectedly against the default SQLite database | Point DATABASE_URL at a PostgreSQL instance (e.g. via docker compose up -d db) as described in TESTING.md, since the test suite expects PostgreSQL |
<!-- sdlc:auto:end troubleshooting -->
