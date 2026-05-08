# flint

[![check](https://github.com/aidrecabrera/flint/actions/workflows/check.yml/badge.svg)](https://github.com/aidrecabrera/flint/actions/workflows/check.yml)
[![generated output](https://github.com/aidrecabrera/flint/actions/workflows/generated-output.yml/badge.svg)](https://github.com/aidrecabrera/flint/actions/workflows/generated-output.yml)
![MIT License](https://img.shields.io/badge/license-MIT-black?style=flat-square)
![FastAPI](https://img.shields.io/badge/FastAPI-backend%20only-black?style=flat-square)
![uv](https://img.shields.io/badge/uv-lockfile%20first-black?style=flat-square)
![Ruff](https://img.shields.io/badge/Ruff-lint%20%2B%20format-black?style=flat-square)

Flint is a backend-only FastAPI template that proves every generated project works,
then keeps that project maintainable after the first commit.

It is not trying to be the most configurable FastAPI generator, and it is not a
full-stack starter. Flint is for developers who want a typed, tested, secure,
upgradeable API backend without inheriting React, five database choices, GraphQL,
queues, observability vendors, or deployment machinery they need to delete.

```bash
uvx flint new my-api
cd my-api
cp .env.example .env
just dev
```

## Positioning

| Template | Best fit |
|---|---|
| `full-stack-fastapi-template` | FastAPI plus React plus a full app stack |
| `s3rius/FastAPI-template` | Maximum generator configurability |
| `flint` | Backend-only FastAPI APIs that are proven, typed, tested, secure, and upgradeable |

Flint competes on trust: fewer choices, stricter defaults, generated-output CI,
real auth, working migrations, standard errors, useful logs, and first-class upgrades.

## Profiles

Only three profiles are official:

| Profile | Includes | Excludes |
|---|---|---|
| `minimal` | FastAPI, uv, Ruff, Pyright, pytest, pydantic-settings, health checks, typed settings, standard JSON errors, request IDs, structured logs, GitHub Actions | database, auth, Docker |
| `api` | `minimal` plus PostgreSQL, SQLModel, Alembic, Docker Compose for local Postgres, database fixtures, migration commands, database tests | auth, workers, vendor observability |
| `saas` | `api` plus users, register, login, current user, logout, revoke all sessions, password hashing, access tokens, refresh token rotation, hashed refresh-token storage, password reset token model, email verification token model, permissions, admin-only route example, auth tests | OAuth, billing, multi-tenancy |

Generate explicitly:

```bash
uvx flint new my-api --profile minimal
uvx flint new my-api --profile api
uvx flint new my-api --profile saas
```

## Proof

The `generated output` workflow generates every official profile and runs the checks
developers will run after generation:

| Gate | Minimal | API | SaaS |
|---|---:|---:|---:|
| `uv sync --locked` | yes | yes | yes |
| `just check` | yes | yes | yes |
| OpenAPI export | yes | yes | yes |
| migration drift check | n/a | yes | yes |
| backend Docker image build | n/a | yes | yes |
| Docker Compose build | n/a | yes | yes |

The same workflow also tests the Copier update path through `flint upgrade`.
The upgrade test builds a temporary tagged template repository, generates a project
from `v0.1.0`, tags a template update as `v0.1.1`, runs `flint upgrade`, and confirms
the generated project receives the update before `just check` passes.

## CLI

```bash
flint new my-api
flint new my-api --profile saas --python-version 3.13
flint profiles
flint info
flint doctor
flint check
flint upgrade
```

`flint new` wraps Copier so users do not need to remember Copier syntax. It supports
the product-level flags: `--profile`, `--name`, `--package-name`, `--python-version`,
`--no-git`, `--overwrite`, `--quiet`, `--dry-run`, and `--trust`.

## Generated Commands

Every generated project includes:

```bash
just install
just dev
just fmt
just lint
just typecheck
just test
just check
just openapi
```

The `api` and `saas` profiles also include:

```bash
just db
just db-stop
just db-logs
just db-reset
just revision "message"
just migrate
just downgrade
just migration-check
just docker-build
```

## API Defaults

Generated APIs include:

- `/health/live` and `/health/ready`
- `/api/v1` prefix for versioned feature routes
- stable JSON error responses with request IDs
- request ID middleware using `X-Request-ID`
- local human-readable request logs
- production JSON logs
- typed response models
- OpenAPI export through `just openapi`

Error shape:

```json
{
  "error": {
    "code": "auth.invalid_credentials",
    "message": "Invalid email or password.",
    "request_id": "req_..."
  }
}
```

## Security

Generated projects fail during production settings load when unsafe defaults remain:

- default `SECRET_KEY`
- `DEBUG=true`
- wildcard CORS
- local development database URL

The SaaS profile stores hashed refresh tokens, rotates refresh tokens, rejects reuse,
uses strong password hashing through `pwdlib[argon2]`, and avoids raw token storage.

## Upgrades

Generated projects include `.copier-answers.yml`, `.flint.toml`, `.flint-version`,
and `.flint-profile`.

```bash
flint doctor
flint upgrade
```

`flint doctor` checks project metadata, tool availability, Git cleanliness, lockfile
presence, environment keys, unsafe settings, dependency sync, template updates, lint,
typecheck, tests, migrations when present, and Docker Compose availability when used.

`flint upgrade` requires a clean Git tree, runs Copier update, detects conflict
markers, syncs dependencies with `uv sync --locked`, and runs `just check`.

## Fixed Choices

These choices are intentionally fixed in core:

- FastAPI
- uv
- Ruff for linting and formatting
- Pyright
- pytest
- pydantic-settings
- just
- SQLModel and Alembic for database profiles
- PostgreSQL for database profiles
- GitHub Actions

## Non-Goals

These do not belong in the core template:

- React, Next.js, Vue
- GraphQL
- MongoDB
- multiple ORM choices
- Kafka
- Kubernetes
- Terraform
- admin dashboards
- Stripe billing
- OAuth
- multi-tenancy
- Celery or background workers
- Prometheus, OpenTelemetry, Sentry
- Redis
- AI integrations

Those can become recipes. Core stays small enough to test completely.

## Example Output

Public example repositories are part of the release process:

- [`flint-example-minimal`](https://github.com/aidrecabrera/flint-example-minimal)
- [`flint-example-api`](https://github.com/aidrecabrera/flint-example-api)
- [`flint-example-saas`](https://github.com/aidrecabrera/flint-example-saas)

Each example should be regenerated on release and keep its own CI green so users can
inspect the real output before adopting Flint. The `publish examples` workflow
regenerates them from the release tag, verifies the generated projects, then force
pushes the result to the example repositories. It requires an `EXAMPLES_TOKEN` secret
with write access to those repositories.
