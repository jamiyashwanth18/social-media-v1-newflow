# Developer Guide

> Maintained by QuorQ AI SDLC. Text between `sdlc:auto` markers is regenerated; anything outside them is yours and is kept.

<!-- sdlc:auto:start status -->
_Up to date._
<!-- sdlc:auto:end status -->

<!-- sdlc:auto:start source -->
Generated from commit `2ddae5f` · model `claude-sonnet-5`
<!-- sdlc:auto:end source -->

<!-- sdlc:auto:start overview -->
Social media - v1 is a generated two-app project: a FastAPI backend (Python, SQLAlchemy, Alembic) exposing a REST API for registration, sign-in, profiles, posts and follows, and a Vite + React 19 SPA frontend that implements the approved screens against seeded sample data. The backend defaults to a local SQLite file for easy startup but is designed to run against PostgreSQL 16 (required for its test suite and for deployment), with schema managed entirely through Alembic migrations run at startup. The frontend talks to the backend through a generated typed API client (openapi-fetch + openapi-typescript) and stores the bearer session token in localStorage.
<!-- sdlc:auto:end overview -->

<!-- sdlc:auto:start prerequisites -->
- Node.js (for the Vite 6 / React 19 frontend)
- Python 3.12 (per backend/Dockerfile)
- PostgreSQL 16 (required for backend tests and the deployed environment; see docker-compose.yml)
- Docker and Docker Compose (optional, to run the Postgres service locally)
<!-- sdlc:auto:end prerequisites -->

<!-- sdlc:auto:start setup -->
1. Clone the repository.
2. cd backend && pip install -r requirements.txt
3. uvicorn app.main:app --reload  # starts the API on http://localhost:8000 against a local SQLite app.db by default
4. In a second terminal: cd frontend && npm install
5. npm run dev  # starts the Vite dev server on http://localhost:5173, CORS-allowed by the backend by default
6. (Optional, for Postgres instead of SQLite, or to run backend tests) docker compose up -d db  # Postgres 16 on localhost:5432, then set DATABASE_URL accordingly before starting the backend
<!-- sdlc:auto:end setup -->

<!-- sdlc:auto:start run -->
| Name | Command | Description |
|---|---|---|
| backend dev | `uvicorn app.main:app --reload` | Runs the FastAPI app from backend/; applies Alembic migrations and seeds initial users on startup (app/main.py, app/seed.py). |
| frontend dev | `npm run dev` | Starts the Vite dev server for the React SPA. |
| frontend build | `npm run build` | Bundles the frontend with Vite; does not typecheck. |
| frontend preview | `npm run preview` | Serves the built frontend bundle locally. |
| frontend typecheck | `npm run typecheck` | Runs tsc --noEmit over the frontend. |
| db up | `docker compose up -d db` | Starts the Postgres 16 container defined in docker-compose.yml. |
| regenerate API client | `npm run gen:api` | Exports the backend's OpenAPI schema and regenerates frontend/src/api/schema.ts (run from frontend/). |
<!-- sdlc:auto:end run -->

<!-- sdlc:auto:start structure -->
| Path | Purpose |
|---|---|
| `.devcontainer` | Dev container configuration for a consistent local environment. |
| `.github` | CI/CD workflow (.github/workflows/deploy.yml) that builds and pushes the backend image and deploys the frontend via AWS Amplify. |
| `.quorq` | Platform metadata (project-start.json, handoff.json) used by the Quorq AI SDLC platform. |
| `backend` | FastAPI service: app code, Alembic migrations, tests and scripts. |
| `backend/app` | Application code: entrypoint (main.py), models, schemas, auth, database session handling, and routers/ (one router per API component). |
| `backend/alembic` | Alembic migration environment and versioned migration scripts that define the database schema. |
| `backend/scripts` | Utility scripts: export_openapi.py (generates the OpenAPI document) and smoke.py. |
| `backend/tests` | Pytest suite: unit/ and integration/ tests, plus shared fixtures/helpers. |
| `frontend` | Vite + React 19 single-page app implementing the approved screens. |
| `frontend/src` | Application source: screens/, blocks/, api/ (generated client and schema), lib/ (utilities, brand tokens, icons) and App.tsx/main.tsx entrypoints. |
| `frontend/e2e` | Playwright end-to-end specs and support fixtures, run against a locally built app or a deployed URL. |
<!-- sdlc:auto:end structure -->

<!-- sdlc:auto:start conventions -->
- Pydantic models inherit ApiModel (app/api_model.py), which serializes JSON fields as camelCase while Python code stays snake_case.
- One router per architecture component (auth, session, users, account, posts) and one route per endpoint in the API spec; unimplemented routes return a typed StubResponse rather than failing.
- Database schema is owned entirely by Alembic migrations (backend/alembic/versions/) and applied on app startup; models never use create_all for schema changes.
- Primary keys are UUID strings generated with uuid4() at row-creation time.
- Soft deletion pattern: rows like Post use a nullable removed_at timestamp instead of being deleted.
- Session tokens are stored only as a hash (UserSession.token_hash); the raw token is never persisted.
- Backend tests are split into tests/unit and tests/integration, and named so a test for a tracked test case contains that case's id (e.g. tc102) per TESTING.md.
- Frontend screens live one-per-file in src/screens/, built from the shared component/icon vocabulary in src/lib/ui.tsx and src/lib/icons.tsx and the brand tokens in src/lib/brand.ts/index.css.
- Frontend component tests sit beside the component they cover (e.g. Feed.test.tsx next to Feed.tsx); Playwright e2e specs live separately under e2e/.
- The frontend API client (src/api/client.ts, src/api/schema.ts) is generated via npm run gen:api from the backend's OpenAPI document and is excluded from lint/coverage as generated code.
- CORS allowed origins are configured via the ALLOWED_ORIGINS env var; default allows the local Vite dev server only.
<!-- sdlc:auto:end conventions -->

<!-- sdlc:auto:start testing -->
| Name | Command | Description |
|---|---|---|
| backend tests | `pytest` | Runs the backend unit and integration suite (requires PostgreSQL; see TESTING.md); writes a JUnit report to backend/reports/junit/pytest.xml. |
| backend lint | `ruff check .` | Lints the backend code per backend/ruff.toml. |
| backend format | `ruff format .` | Formats the backend code with ruff. |
| frontend unit tests | `npm test` | Runs Vitest component tests (vitest run --passWithNoTests) with coverage and a JUnit report under frontend/reports/junit/. |
| frontend lint | `npm run lint` | Runs ESLint over the whole frontend app; this is the gate the platform runs during development. |
| frontend e2e install | `npm run test:e2e:install` | Installs the Chromium browser Playwright needs. |
| frontend e2e tests | `npm run test:e2e` | Runs Playwright acceptance tests from frontend/e2e/, building/serving the app locally unless E2E_BASE_URL is set. |
<!-- sdlc:auto:end testing -->

<!-- sdlc:auto:start troubleshooting -->
| Problem | Solution |
|---|---|
| Frontend requests to the backend fail with a CORS error in the browser console. | Set the backend's ALLOWED_ORIGINS env var to include the frontend's origin (comma-separated); by default only http://localhost:5173 and http://127.0.0.1:5173 are allowed. |
| `pytest` fails to import `app` or cannot find a Postgres database. | Run pytest from backend/ (pytest.ini adds the current directory to pythonpath) and ensure a PostgreSQL 16 instance is reachable, e.g. via `docker compose up -d db`, per TESTING.md. |
| Backend fails at startup with an error about alembic.ini missing. | Run the app from the backend/ directory (or from the built Docker image) so alembic.ini and alembic/ sit beside app/, as app/main.py expects. |
| `npm run build` succeeds but `tsc` reports type errors. | Run `npm run typecheck`; the build step does not typecheck, so type errors (e.g. from untyped useState) can slip through build but should be fixed before relying on the app further. |
| Playwright e2e tests fail to start the backend. | The webServer config launches the backend from backend/.venv/bin/python; create that virtualenv and install backend/requirements.txt there, or set E2E_BASE_URL to run against an already-deployed instance instead. |
<!-- sdlc:auto:end troubleshooting -->
