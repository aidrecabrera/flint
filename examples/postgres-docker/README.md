# postgres-docker


## Prerequisites

- [Python 3.12+](https://www.python.org/)
- [uv](https://docs.astral.sh/uv/)
- [just](https://github.com/casey/just)

- [Docker](https://www.docker.com/)


## Setup

```bash
cp .env.example .env

just db

just install

just revision "initial"
just migrate

just dev
```

API: http://localhost:8000

Docs: http://localhost:8000/docs

## Commands

| Command | Description |
|---|---|
| `just install` | Install dependencies |
| `just dev` | Run development server |
| `just test` | Run tests |
| `just lint` | Lint code |
| `just fmt` | Format code |
| `just typecheck` | Run type checker |
| `just check` | Run all checks (lint, format, types, tests) |

| `just migrate` | Apply migrations |
| `just revision "message"` | Create a new migration |
| `just downgrade` | Rollback last migration |


| `just db` | Start postgres |
| `just db-stop` | Stop postgres |
| `just db-logs` | Tail postgres logs |


| `just up` | Start all services |
| `just down` | Stop all services |
| `just logs` | Tail all logs |


## Environment Variables

| Variable | Description | Default |
|---|---|---|
| `DEBUG` | Debug mode | `false` |
| `CORS_ORIGINS` | Allowed CORS origins | `["http://localhost:3000"]` |

| `DATABASE_URL` | Database connection string | see `.env.example` |





## Database


Postgres runs via Docker. `just db` starts it.


After changing models, create and apply a migration:

```bash
just revision "describe your change"
just migrate
```


## Project Structure

```
app/
├── main.py         — app entry point, middleware, routers
├── config.py       — settings from environment variables
├── errors.py       — exception classes and handlers
├── routers/
│   └── health.py   — health check endpoint

├── db.py           — database engine
├── dependencies.py — get_session dependency
├── models.py       — SQLModel table models and schemas


```