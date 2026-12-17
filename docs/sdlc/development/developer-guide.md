# Developer Guide

> Maintained by QuorQ AI SDLC. Text between `sdlc:auto` markers is regenerated; anything outside them is yours and is kept.

<!-- sdlc:auto:start status -->
_Up to date._
<!-- sdlc:auto:end status -->

<!-- sdlc:auto:start source -->
Generated from commit `ca61c6a` · model `claude-sonnet-5`
<!-- sdlc:auto:end source -->

<!-- sdlc:auto:start overview -->
Social media - v1 is a generated two-app repository: a React 19 + Vite single-page frontend (the approved, reviewed UI, currently running on seeded sample data) and a FastAPI 0.115 backend that implements the approved data model and REST API (auth, profiles, posts, replies, likes, follows, reports, and feeds) on top of SQLAlchemy models with Alembic migrations. The backend defaults to a local SQLite file for zero-setup development and expects PostgreSQL 16 in deployment/tests; the frontend talks to it through a generated openapi-fetch client (src/api/client.ts, regenerated with npm run gen:api) but the shipped screens still render from seeded data rather than live calls.
<!-- sdlc:auto:end overview -->

<!-- sdlc:auto:start prerequisites -->
- Node.js (for the frontend, Vite 6 / React 19 toolchain)
- Python 3.12 (matches backend/Dockerfile)
- pip
- PostgreSQL 16 (for backend tests and production; see docker-compose.yml)
- Docker and Docker Compose (optional, to run the PostgreSQL service)
<!-- sdlc:auto:end prerequisites -->

<!-- sdlc:auto:start setup -->
1. Clone the repository
2. Backend: cd backend && pip install -r requirements.txt
3. Optionally start a local PostgreSQL instance: docker compose up -d db (from the repo root)
4. Set DATABASE_URL if not using the SQLite default (backend/app/database.py falls back to sqlite:///./app.db)
5. Start the backend: uvicorn app.main:app --reload (it runs Alembic migrations and seeding automatically on startup)
6. Frontend: cd frontend && npm install
7. Start the frontend: npm run dev (served by Vite, default dev server at http://localhost:5173, CORS-allowed by the backend by default)
<!-- sdlc:auto:end setup -->

<!-- sdlc:auto:start run -->
| Name | Command | Description |
|---|---|---|
| backend dev | `uvicorn app.main:app --reload` | Runs the FastAPI app from backend/, applying migrations and seeding on startup |
| frontend dev | `npm run dev` | Starts the Vite dev server for the React SPA |
| frontend build | `npm run build` | Bundles the frontend for deployment (does not typecheck) |
| frontend preview | `npm run preview` | Serves the production build locally |
| gen:api | `npm run gen:api` | Exports the backend's OpenAPI spec and regenerates the typed frontend API client/schema |
| db | `docker compose up -d db` | Starts a local PostgreSQL 16 container defined in docker-compose.yml |
<!-- sdlc:auto:end run -->

<!-- sdlc:auto:start structure -->
| Path | Purpose |
|---|---|
| `backend/` | FastAPI service: app code, Alembic migrations, tests, Dockerfile |
| `backend/app` | Application code: main entrypoint, models, schemas, routers, auth, database, seeding |
| `backend/alembic` | Alembic migration environment and versioned migration scripts |
| `backend/tests` | Unit and integration tests (pytest), organized per user story |
| `backend/scripts` | Helper scripts: OpenAPI export and a smoke test |
| `frontend/` | React + Vite single-page app: approved, reviewed UI screens |
| `frontend/src` | App source: screens, reusable blocks/UI library, generated API client, lib utilities |
| `frontend/e2e` | Playwright end-to-end specs and support fixtures |
| `.github/workflows` | CI/CD: builds and pushes the backend image, builds and deploys the frontend to AWS Amplify |
| `.devcontainer` | VS Code/devcontainer configuration for a consistent dev environment |
| `.quorq` | Quorq platform metadata for this project (not application code) |
<!-- sdlc:auto:end structure -->

<!-- sdlc:auto:start conventions -->
- One router per architecture component (auth, account, users, posts, replies, feed, session), one route per API-spec endpoint
- All request/response models inherit ApiModel, which serializes fields as camelCase JSON over snake_case Python attributes
- Entities use UUID strings as primary keys, generated with uuid4()
- Posts use soft deletion (removed_at timestamp) rather than row deletion, keeping them out of feeds/profiles while preserving the record
- Validation (required fields, length limits) is enforced in Pydantic schemas, not manually in route handlers
- Reusable domain errors are predefined objects in app/errors.py and referenced both for raising and for OpenAPI 'responses' documentation
- Database schema changes go through Alembic migrations (backend/alembic/versions), never SQLAlchemy create_all
- Backend session handling is DB-backed (sessions table) so logout/expiry can be enforced server-side, not just via token expiry
- Frontend screens live one-per-file under src/screens/; shared UI/icon/theme vocabulary lives in src/lib and src/blocks
- Frontend uses a generated typed API client (src/api/client.ts, src/api/schema.ts) kept in sync with the backend via npm run gen:api
<!-- sdlc:auto:end conventions -->

<!-- sdlc:auto:start testing -->
| Name | Command | Description |
|---|---|---|
| backend unit+integration tests | `pytest` | Runs backend/tests (unit and integration); requires PostgreSQL per TESTING.md, writes a JUnit report to reports/junit/pytest.xml |
| backend lint | `ruff check .` | Lints the backend Python code |
| backend format check | `ruff format .` | Formats/checks formatting of backend Python code |
| frontend unit tests | `npm run test` | Runs Vitest component tests under src/, with coverage and a JUnit report at reports/junit/vitest.xml |
| frontend e2e tests | `npm run test:e2e` | Runs Playwright specs from e2e/; boots the backend and a built frontend preview automatically unless E2E_BASE_URL is set |
| frontend e2e browser install | `npm run test:e2e:install` | Installs the Chromium browser Playwright needs |
| frontend lint | `npm run lint` | Runs ESLint over the frontend app (gate used by the platform) |
| frontend typecheck | `npm run typecheck` | Runs tsc --noEmit (not run by npm run build) |
<!-- sdlc:auto:end testing -->

<!-- sdlc:auto:start troubleshooting -->
| Problem | Solution |
|---|---|
| `pytest` run from the repo root fails with `ModuleNotFoundError: No module named 'app'` | Run pytest from the backend/ directory; backend/pytest.ini sets pythonpath=. relative to that folder |
| Backend fails to start with an error about alembic.ini being missing | Ensure alembic.ini and the alembic/ directory sit beside backend/app (as copied in backend/Dockerfile); app/main.py requires both to run migrations on startup |
| Frontend calls to the API are blocked by the browser (CORS) | Set the backend's ALLOWED_ORIGINS environment variable to a comma-separated list including the frontend's origin; without it only http://localhost:5173 and http://127.0.0.1:5173 are allowed |
| Backend tests fail or behave unexpectedly against the default SQLite database | Point DATABASE_URL at a PostgreSQL 16 instance (e.g. via docker compose up -d db) as described in TESTING.md; SQLite is only the zero-setup default for local development |
| Frontend screens don't reflect real backend data | This is expected: per frontend/README.md the generated screens render from seeded sample data, not live API calls; wiring a screen to its endpoint is separate work |
<!-- sdlc:auto:end troubleshooting -->
