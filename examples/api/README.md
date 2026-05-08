# Api


Generated with Flint using the `api` profile.

## Quickstart

```bash
cp .env.example .env
just install

just db
just revision "initial"
just migrate

just dev
```

API: http://localhost:8000

Docs: http://localhost:8000/docs

Live health: http://localhost:8000/health/live

Ready health: http://localhost:8000/health/ready

## Profile


`api` includes everything in `minimal`, plus PostgreSQL, SQLModel, Alembic migrations,
Docker Compose for local database development, database fixtures, migration commands,
and database tests.


## Commands

| Command | Description |
|---|---|
| `just install` | Sync dependencies with uv |
| `just lock` | Update `uv.lock` |
| `just dev` | Run the development server |
| `just test` | Run tests |
| `just lint` | Lint code with Ruff |
| `just fmt` | Format code and apply safe Ruff fixes |
| `just typecheck` | Run Pyright |
| `just check` | Run lint, format check, typecheck, and tests |
| `just audit` | Audit installed dependencies |
| `just secret-scan` | Scan the repository for common committed secrets |
| `just security-check` | Run dependency audit and secret scan |

| `just revision "message"` | Create an Alembic migration |
| `just migrate` | Apply migrations |
| `just downgrade` | Roll back one migration |
| `just migration-check` | Check for missing model migrations |
| `just docker-build` | Build the application container image |


| `just db` | Start local PostgreSQL |
| `just db-stop` | Stop local PostgreSQL |
| `just db-logs` | Tail local PostgreSQL logs |


## Configuration

Copy `.env.example` to `.env` before running the app locally.

| Variable | Description | Default |
|---|---|---|
| `APP_NAME` | Application name shown in OpenAPI | `Api` |
| `APP_ENV` | `local`, `test`, or `production` | `local` |
| `DEBUG` | Debug mode | `false` |
| `API_V1_PREFIX` | Prefix for versioned API routes | `/api/v1` |
| `BACKEND_CORS_ORIGINS` | Allowed CORS origins | `["http://localhost:3000","http://localhost:5173"]` |
| `LOG_LEVEL` | Python logging level | `INFO` |
| `COOKIE_SECURE` | Secure cookie flag for future cookie auth | `false` |
| `COOKIE_SAMESITE` | SameSite policy for future cookie auth | `lax` |

| `DATABASE_URL` | Database connection string | see `.env.example` |



When `APP_ENV=production`, startup fails if unsafe defaults remain: debug mode,
wildcard CORS, insecure cookie settings, local database URLs, or default secrets.


## Database

The database path is intentionally singular: PostgreSQL, SQLModel, and Alembic.

```bash
just revision "describe your change"
just migration-check
just migrate
just downgrade
```



## Error Responses

Errors use a stable envelope:

```json
{
  "error": {
    "code": "request.validation_failed",
    "message": "Request validation failed.",
    "request_id": "..."
  }
}
```

Standard codes include `request.validation_failed`, `auth.invalid_credentials`,
`auth.expired_token`, `auth.insufficient_permissions`, `auth.inactive_user`,
`auth.unverified_user`, `users.email_taken`, `database.conflict`, and
`system.internal_error`.

## Upgrades

Flint projects keep Copier metadata in `.copier-answers.yml`.

```bash
flint doctor
flint upgrade
```

`flint upgrade` requires a clean Git tree, runs Copier update, checks for conflict
markers, syncs dependencies with `uv sync --locked`, and runs `just check`.

## Deployment Checklist

Before deploying:

- set `APP_ENV=production`
- set a real `SECRET_KEY`

- set `DATABASE_URL` to production PostgreSQL
- run `just migrate`

- set explicit `BACKEND_CORS_ORIGINS`
- keep `DEBUG=false`
- run `uv sync --locked`
- run `just check`
- run `just openapi`
- configure HTTPS at the edge
- configure error reporting if the app needs it

## Structure

```text
app/
├── main.py          app entry point, middleware, routers
├── config.py        typed settings and production guards
├── errors.py        standard JSON error responses
├── observability.py request IDs and structured request logs
├── routers/
│   └── health.py    health check endpoint

├── db.py            database engine
├── dependencies.py  session dependency
├── models.py        SQLModel table models and schemas


```
