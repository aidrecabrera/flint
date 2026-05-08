# Saas


Generated with Flint using the `saas` profile.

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


`saas` includes everything in `api`, plus users, registration, login, current-user,
password hashing, refresh token rotation, hashed refresh-token storage, logout,
revoke-all-sessions, password reset token models, email verification token models,
safe password reset routes, safe email verification routes, basic permissions, an
admin-only route example, and auth tests.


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
| `APP_NAME` | Application name shown in OpenAPI | `Saas` |
| `APP_ENV` | `local`, `test`, or `production` | `local` |
| `DEBUG` | Debug mode | `false` |
| `API_V1_PREFIX` | Prefix for versioned API routes | `/api/v1` |
| `BACKEND_CORS_ORIGINS` | Allowed CORS origins | `["http://localhost:3000","http://localhost:5173"]` |
| `LOG_LEVEL` | Python logging level | `INFO` |
| `COOKIE_SECURE` | Secure cookie flag for future cookie auth | `false` |
| `COOKIE_SAMESITE` | SameSite policy for future cookie auth | `lax` |

| `DATABASE_URL` | Database connection string | see `.env.example` |


| `SECRET_KEY` | JWT signing secret | local placeholder, change for deploy |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | Access token lifetime | `30` |
| `REFRESH_TOKEN_EXPIRE_DAYS` | Refresh token lifetime | `30` |
| `PASSWORD_RESET_TOKEN_EXPIRE_MINUTES` | Password reset token lifetime | `60` |
| `EMAIL_VERIFICATION_TOKEN_EXPIRE_HOURS` | Email verification token lifetime | `24` |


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



## Auth

Register:

```bash
curl -X POST http://localhost:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email": "you@example.com", "password": "yourpassword"}'
```

Login:

```bash
curl -X POST http://localhost:8000/api/v1/auth/token \
  -H "Content-Type: application/json" \
  -d '{"email": "you@example.com", "password": "yourpassword"}'
```

Refresh:

```bash
curl -X POST http://localhost:8000/api/v1/auth/refresh \
  -H "Content-Type: application/json" \
  -d '{"refresh_token": "<refresh_token>"}'
```

Current user:

```bash
curl http://localhost:8000/api/v1/auth/me \
  -H "Authorization: Bearer <access_token>"
```

Request password reset:

```bash
curl -X POST http://localhost:8000/api/v1/auth/password-reset/request \
  -H "Content-Type: application/json" \
  -d '{"email": "you@example.com"}'
```

Request email verification:

```bash
curl -X POST http://localhost:8000/api/v1/auth/email-verification/request \
  -H "Content-Type: application/json" \
  -d '{"email": "you@example.com"}'
```

Password reset and email verification requests return the same response whether the
email exists or not. Tokens are stored hashed and are single-use. The generated app
includes delivery hook functions in `app/auth/delivery.py`; connect those to your
email provider before production.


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


└── auth/
    ├── models.py       user and token tables
    ├── schemas.py      request/response schemas
    ├── utils.py        password hashing and token helpers
    ├── dependencies.py current-user and permission dependencies
    └── routes.py       auth routes

```
