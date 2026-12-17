# Developer Guide

> Maintained by QuorQ AI SDLC. Text between `sdlc:auto` markers is regenerated; anything outside them is yours and is kept.

<!-- sdlc:auto:start status -->
_Up to date._
<!-- sdlc:auto:end status -->

<!-- sdlc:auto:start source -->
Generated from commit `1675ba2` · model `claude-sonnet-5`
<!-- sdlc:auto:end source -->

<!-- sdlc:auto:start overview -->
Social media - v1 is a generated two-app repository: a Vite + React 19 single-page frontend containing the approved, reviewed screens (currently running against seeded sample data), and a FastAPI 0.115 backend that implements the US-001/US-002/US-004 slice (registration, login/logout, session handling, and public profile/post viewing) with the rest of the API scaffolded as typed stubs. The backend persists data via SQLAlchemy models, with schema managed entirely through Alembic migrations, and defaults to a local SQLite file so it runs with no external database; PostgreSQL 16 is the approved production database (and is required for the backend's own pytest suite). The frontend talks to the backend through a generated openapi-fetch client (src/api/client.ts, regenerated from the backend's OpenAPI document) and intends AWS deployment (Amplify for the frontend, ECR/image-based for the backend) via the included GitHub Actions workflow.
<!-- sdlc:auto:end overview -->

<!-- sdlc:auto:start prerequisites -->
- Node.js (for npm/Vite/React 19/TypeScript tooling)
- Python 3.12
- pip
- PostgreSQL 16 (required for backend pytest; optional for local dev, where SQLite is the default)
- Docker and Docker Compose (optional, to run the bundled Postgres service)
<!-- sdlc:auto:end prerequisites -->

<!-- sdlc:auto:start setup -->
1. Clone the repository.
2. Frontend: cd frontend && npm install
3. Backend: cd backend && pip install -r requirements.txt
4. (Optional, for Postgres-backed local dev/tests) from the repo root: docker-compose up -d db
5. Copy .env.example to .env and fill in values as needed (e.g. DATABASE_URL to point at Postgres instead of the SQLite default).
<!-- sdlc:auto:end setup -->

<!-- sdlc:auto:start run -->
| Name | Command | Description |
|---|---|---|
| frontend dev | `npm run dev` | Starts the Vite dev server for the SPA (run from frontend/). |
| backend dev | `uvicorn app.main:app --reload` | Runs the FastAPI app with auto-reload (run from backend/); applies Alembic migrations and seeds initial users on startup. |
| frontend build | `npm run build` | Bundles the frontend with Vite; does not typecheck. |
| frontend preview | `npm run preview` | Serves the built frontend bundle locally. |
| frontend typecheck | `npm run typecheck` | Runs tsc --noEmit over the frontend. |
| db (optional) | `docker-compose up -d db` | Starts a local PostgreSQL 16 container (repo root) as an alternative to the SQLite default. |
| generate API client | `npm run gen:api` | Exports the backend's OpenAPI spec and regenerates the typed frontend API client (frontend/src/api/schema.ts) from it. |
<!-- sdlc:auto:end run -->

<!-- sdlc:auto:start structure -->
| Path | Purpose |
|---|---|
| `frontend` | Vite + React 19 SPA: approved screens, navigation shell, API client, and tests. |
| `frontend/src` | Application source: screens, blocks (shared UI components), lib (api/auth/ui helpers), and the generated API client. |
| `frontend/e2e` | Playwright acceptance test specs and support fixtures. |
| `backend` | FastAPI service: app code, Alembic migrations, Dockerfile, tests, and helper scripts. |
| `backend/app` | FastAPI application: entrypoint (main.py), models, schemas, auth, database session handling, and routers. |
| `backend/alembic` | Alembic migration environment and versioned migration scripts that define the database schema. |
| `backend/tests` | Unit and integration tests, plus shared fixtures/conftest files. |
| `backend/scripts` | Developer scripts: OpenAPI export and a smoke-test script. |
| `.github/workflows` | CI/CD: deploy.yml builds/pushes the backend image and deploys the frontend to AWS Amplify on push to main. |
| `.quorq` | Platform metadata for this project (handoff and project-start records from the Quorq AI SDLC platform). |
<!-- sdlc:auto:end structure -->

<!-- sdlc:auto:start conventions -->
- Backend JSON uses camelCase via a shared ApiModel base (app/api_model.py) that all Pydantic schemas inherit from.
- One FastAPI router per architecture component that owns endpoints (backend/app/routers/), included from app/main.py.
- Unimplemented routes return a typed StubResponse rather than erroring, keeping the service startable and the OpenAPI document complete.
- Database schema changes only via Alembic migrations under backend/alembic/versions/; the app never uses SQLAlchemy's create_all, and runs `alembic upgrade head` automatically on startup.
- Sessions are tracked server-side in a sessions table storing only a token hash (never the raw bearer token), enabling server-side logout/expiry.
- Soft deletes: removed rows (e.g. Post) keep their record with a `removed_at` timestamp rather than being deleted.
- Frontend screens live one-per-file under src/screens/, routed from src/App.tsx; shared UI vocabulary lives in src/lib/ui.tsx and src/lib/icons.tsx; brand tokens in src/lib/brand.ts and src/index.css.
- Frontend never calls fetch directly for the API; all calls go through the generated openapi-fetch client in src/api/client.ts, regenerated via `npm run gen:api`.
- Session bearer token is stored in localStorage (src/lib/api.ts) and attached to API calls ahead of the shared project bearer.
<!-- sdlc:auto:end conventions -->

<!-- sdlc:auto:start testing -->
| Name | Command | Description |
|---|---|---|
| frontend unit tests | `npm test` | Runs Vitest component tests located beside the components they cover. |
| frontend e2e tests | `npm run test:e2e` | Runs Playwright acceptance tests from frontend/e2e; boots the backend (via its own virtualenv) and a built/preview frontend if E2E_BASE_URL is not set. |
| frontend e2e browser install | `npm run test:e2e:install` | Installs the Chromium browser Playwright needs. |
| frontend lint | `npm run lint` | Runs ESLint over the frontend app; used as a gate during development. |
| backend tests | `pytest` | Runs backend unit and integration tests (requires PostgreSQL; see TESTING.md). |
| backend lint | `ruff check .` | Lints the backend Python code. |
| backend format check | `ruff format .` | Formats/checks formatting of backend Python code. |
<!-- sdlc:auto:end testing -->

<!-- sdlc:auto:start troubleshooting -->
| Problem | Solution |
|---|---|
| Backend fails to start or raises a RuntimeError mentioning alembic.ini is missing. | Ensure alembic.ini and the alembic/ directory are present beside backend/app (the Dockerfile copies both into the image); run the app from the backend/ directory. |
| Frontend cannot reach the backend / CORS errors in the browser. | Set ALLOWED_ORIGINS on the backend to the frontend's origin (comma-separated); in local dev the backend already allows http://localhost:5173 and http://127.0.0.1:5173 by default. |
| `npm run build` succeeds but the app doesn't actually typecheck cleanly. | `npm run build` does not run tsc; run `npm run typecheck` separately to catch type errors before shipping. |
| `pytest` fails or can't connect to a database. | Backend tests require PostgreSQL (see TESTING.md); start it with `docker-compose up -d db` from the repo root and point DATABASE_URL at it, or configure as described in TESTING.md. |
| Playwright e2e tests fail to start the backend. | The webServer config expects a backend virtualenv at backend/.venv; create it and install backend/requirements.txt there before running `npm run test:e2e`, or set E2E_BASE_URL to run against an already-deployed instance instead. |
| A bare `pytest` run from backend/ can't import `app`. | Run pytest from the backend/ directory so pytest.ini's `pythonpath = .` applies, making `app` importable. |
<!-- sdlc:auto:end troubleshooting -->
