# Stack pack: Python + FastAPI
Pin current supported Python and FastAPI/Pydantic at project start; record in ADR and lockfile.

## Layout
```
app/ {api/ (routers), core/ (config, security), services/, repositories/, models/ (ORM), schemas/ (Pydantic), main.py}
migrations/ (Alembic)  tests/{unit,integration,e2e}/  pyproject.toml  Dockerfile  .env.example
```
- Dependency injection via `Depends`; settings via pydantic-settings (env only).

## Tooling
- Tests: pytest (+ pytest-asyncio, httpx AsyncClient, testcontainers for DB). E2E: Playwright (Python or JS). Contract: schemathesis against the OpenAPI.
- Lint/format: ruff (lint + format) or black+flake8. Typecheck: mypy or pyright (strict for app/).
- Audit: pip-audit; SAST: bandit / Semgrep.

## state.json build.*
- test_command: `pytest -q` · lint_command: `ruff check . && ruff format --check .` · typecheck_command: `mypy app` · e2e_command: `npx playwright test` (or `pytest tests/e2e`)

## Dockerfile pattern
Multi-stage: build wheels/venv (lockfile, no dev deps) -> slim runtime, non-root, `uvicorn`/`gunicorn -k uvicorn.workers.UvicornWorker`, HEALTHCHECK on `/health`.

## CI notes
Cache pip/uv; run migrations against a service-container DB in integration job; export OpenAPI and diff to detect contract drift.

## Pitfalls
- Blocking calls inside async endpoints (use sync defs or threadpool/async drivers).
- Session/transaction lifecycle per request; avoid global sessions; N+1 with ORMs.
- Pydantic models exposing fields unintentionally (mass assignment) — separate Create/Read schemas.
- Timezone-naive datetimes; store UTC. Mutable default args. Missing `response_model`.
- CORS misconfig; secrets in `.env` committed; Alembic autogenerate not reviewed.
