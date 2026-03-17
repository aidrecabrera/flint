# no-db


## Prerequisites

- [Python 3.12+](https://www.python.org/)
- [uv](https://docs.astral.sh/uv/)
- [just](https://github.com/casey/just)


## Setup

```bash
cp .env.example .env

just install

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




## Environment Variables

| Variable | Description | Default |
|---|---|---|
| `DEBUG` | Debug mode | `false` |
| `CORS_ORIGINS` | Allowed CORS origins | `["http://localhost:3000"]` |





## Project Structure

```
app/
├── main.py         — app entry point, middleware, routers
├── config.py       — settings from environment variables
├── errors.py       — exception classes and handlers
├── routers/
│   └── health.py   — health check endpoint


```