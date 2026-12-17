# Developer Guide

> Maintained by QuorQ AI SDLC. Text between `sdlc:auto` markers is regenerated; anything outside them is yours and is kept.

<!-- sdlc:auto:start status -->
_Up to date._
<!-- sdlc:auto:end status -->

<!-- sdlc:auto:start source -->
Generated from commit `b758b83` · model `claude-sonnet-5`
<!-- sdlc:auto:end source -->

<!-- sdlc:auto:start overview -->
Social media - v1 is a Quorq-generated project pairing a FastAPI backend with a React 19 single-page frontend. The frontend is an approved, fully built UI that currently runs on seeded sample data; the backend is a scaffold that only has a health check and a sign-in/auth stub wired up, with every other route a typed placeholder waiting to be implemented. The backend persists to PostgreSQL in production (SQLite by default for a bare local clone) via SQLAlchemy models managed through Alembic migrations, and exposes an OpenAPI schema the frontend's generated API client is built from.
<!-- sdlc:auto:end overview -->

<!-- sdlc:auto:start prerequisites -->
- Node.js (for Vite 6 / React 19, per frontend/package.json)
- Python 3.12 (backend/Dockerfile)
- pip
- Docker and Docker Compose (to run the PostgreSQL service in docker-compose.yml)
- PostgreSQL 16 (required for backend tests, see TESTING.md)
<!-- sdlc:auto:end prerequisites -->

<!-- sdlc:auto:start setup -->
1. Clone the repository
2. Copy .env.example to .env and fill in any required values
3. (optional, for backend tests/Postgres) docker-compose up -d
4. cd backend && pip install -r requirements.txt
5. cd frontend && npm install
<!-- sdlc:auto:end setup -->

<!-- sdlc:auto:start run -->
| Name | Command | Description |
|---|---|---|
| backend dev | `uvicorn app.main:app --reload` | Runs the FastAPI app from backend/ with auto-reload; on startup it applies Alembic migrations and seeds initial users (app/seed.py) |
| frontend dev | `npm run dev` | Starts the Vite dev server for the React SPA from frontend/ |
| frontend build | `npm run build` | Bundles the frontend app with Vite (does not typecheck) |
| frontend preview | `npm run preview` | Serves the production build locally |
| gen:api | `npm run gen:api` | Exports the backend's OpenAPI schema and regenerates frontend/src/api/schema.ts from it |
<!-- sdlc:auto:end run -->

<!-- sdlc:auto:start structure -->
| Path | Purpose |
|---|---|
| `.devcontainer` | Dev container configuration for a cloud/VS Code development environment |
| `.quorq` | Platform metadata (handoff.json) used by the Quorq SDLC platform |
| `backend` | FastAPI service: app code, migrations, tests and scripts |
| `backend/app` | Application code: entrypoint (main.py), models, schemas, auth, database session handling, and routers |
| `backend/alembic` | Alembic migration environment and versioned schema migrations |
| `backend/tests` | Pytest suite split into unit/ and integration/ tests, plus shared fixtures and fakes |
| `backend/scripts` | Helper scripts: exporting the OpenAPI document and a smoke test |
| `frontend` | React 19 + Vite single-page app |
| `frontend/src` | Application source: blocks (reusable UI components), API client/schema, lib (api/navigate/ui/icons helpers), entrypoint |
| `frontend/e2e` | Playwright end-to-end acceptance tests and support fixtures |
<!-- sdlc:auto:end structure -->

<!-- sdlc:auto:start conventions -->
- Backend: one router per architecture component, one route per API-spec endpoint; unimplemented routes return a typed StubResponse rather than erroring
- Backend: one SQLAlchemy model class per entity (models.py) and a Create/Read Pydantic schema pair per entity (schemas.py)
- All Pydantic models inherit ApiModel so JSON fields are camelCase (app/api_model.py)
- Database schema changes only via Alembic migrations (alembic/versions/); SQLAlchemy's create_all is never used for schema management
- Request-scoped DB sessions via the get_db dependency in database.py
- DATABASE_URL defaults to local SQLite for zero-config local runs; set it to point at PostgreSQL for parity with deployment
- Frontend: reusable UI built from a fixed component/icon vocabulary in src/lib/ui.tsx and src/lib/icons.tsx
- Frontend: all backend calls go through the generated client in src/api/client.ts, built by npm run gen:api, never raw fetch
- Test and lint reports are written to fixed reports/junit/ paths (JUnit XML) for platform ingestion
<!-- sdlc:auto:end conventions -->

<!-- sdlc:auto:start testing -->
| Name | Command | Description |
|---|---|---|
| backend tests | `pytest` | Runs the backend unit and integration suite (requires PostgreSQL; see TESTING.md), writing JUnit XML to reports/junit/pytest.xml |
| backend lint | `ruff check .` | Lints the backend codebase |
| backend format | `ruff format .` | Formats the backend codebase |
| frontend unit tests | `npm test` | Runs Vitest component tests under src/, with coverage and JUnit XML output |
| frontend lint | `npm run lint` | Runs ESLint over the frontend app (also used as a development gate) |
| frontend typecheck | `npm run typecheck` | Runs tsc --noEmit (not run by build) |
| frontend e2e | `npm run test:e2e` | Runs Playwright acceptance tests from e2e/; boots backend and frontend locally unless E2E_BASE_URL is set |
| e2e browser install | `npm run test:e2e:install` | Installs the Chromium browser Playwright needs before the first e2e run |
<!-- sdlc:auto:end testing -->

<!-- sdlc:auto:start troubleshooting -->
| Problem | Solution |
|---|---|
| Backend fails to start with an error about alembic.ini being missing | Ensure alembic.ini and the alembic/ directory sit beside app/ (as copied by backend/Dockerfile); restore them if removed |
| Frontend calls to the backend are blocked by the browser with a CORS error | Set ALLOWED_ORIGINS (comma-separated origins) as an environment variable for the backend; locally it already allows http://localhost:5173 |
| pytest fails to connect to a database | Backend tests require PostgreSQL; run docker-compose up -d to start the db service and consult TESTING.md for the expected connection settings |
| npm run test:e2e fails because no browser is installed | Run npm run test:e2e:install first to fetch Chromium |
| npm run build succeeds but tsc reports type errors | Run npm run typecheck separately; the build step does not typecheck by design |
<!-- sdlc:auto:end troubleshooting -->
