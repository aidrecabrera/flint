# flint

![MIT License](https://img.shields.io/badge/license-MIT-black?style=flat-square)
![Copier](https://img.shields.io/badge/copier-template-black?style=flat-square)
![uv](https://img.shields.io/badge/uv-package%20manager-black?style=flat-square)
![Ruff](https://img.shields.io/badge/ruff-linter-black?style=flat-square)

A [Copier](https://github.com/copier-org/copier) template I wrote for myself for
starting Python backend projects.

```bash
copier copy gh:aidrecabrera/flint my-project --trust
```

This exists because scaffolding is annoying. I got tired of burning time on the same
setup work over and over:

- project layout
- pyproject
- [uv](https://docs.astral.sh/uv/)
- [ruff](https://docs.astral.sh/ruff/)
- tests
- type checking
- [FastAPI](https://fastapi.tiangolo.com/) setup
- [SQLModel](https://sqlmodel.tiangolo.com/) setup
- auth wiring
- [Docker](https://www.docker.com/) for local Postgres
- CI

None of this is hard. It is just repetitive. And repetitive setup work is a good way to
waste time and still end up with something inconsistent.

So I wrote the template I wanted to keep using myself.

It is also inspired by the backend structure in
[Polar](https://github.com/polarsource/polar/tree/main/server), especially the idea of
keeping things organized around [FastAPI](https://fastapi.tiangolo.com/) modules,
auth-aware routing, and a backend layout that is practical instead of decorative.

---

## Quick start

### Prerequisites

You need the following installed on your system before using this template:

- [**uv**](https://docs.astral.sh/uv/) - install with:
  ```bash
  # macOS / Linux
  curl -LsSf https://astral.sh/uv/install.sh | sh

  # Windows
  powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.sh | iex"
  ```
- [**just**](https://github.com/casey/just) - install with:
  ```bash
  # macOS
  brew install just

  # Linux
  curl --proto '=https' --tlsv1.2 -sSf https://just.systems/install.sh | bash -s -- --to /usr/local/bin

  # or via cargo
  cargo install just
  ```
- [**Docker**](https://docs.docker.com/get-docker/) *(optional)* - only needed if you
  choose PostgreSQL or enable Docker for the app. Install via
  [Docker Desktop](https://www.docker.com/products/docker-desktop/) or your system
  package manager.
- [**Copier**](https://copier.readthedocs.io/) - install with:
  ```bash
  uv tool install copier
  ```

### Generate a project

```bash
copier copy gh:aidrecabrera/flint my-project --trust
```

### Set up

```bash
cd my-project
cp .env.example .env
```

If you chose PostgreSQL:

```bash
just db
```

Install dependencies:

```bash
just install
```

If the project uses a database:

```bash
just revision "initial"
just migrate
```

Start the app:

```bash
just dev
```

Then open:

- [http://localhost:8000/docs](http://localhost:8000/docs)
- [http://localhost:8000/health](http://localhost:8000/health)

---

## What this is

This template generates a [FastAPI](https://fastapi.tiangolo.com/) project with a few
defaults already decided.

You choose:

- whether the project uses a database
- whether it uses JWT auth
- whether the app itself should be containerized with [Docker](https://www.docker.com/)

If you choose PostgreSQL, the generated project also includes
[Docker Compose](https://docs.docker.com/compose/) for local database development.

---

## Why I did this

Because scaffolding is painful.

Every time I start a backend project, I end up doing the same things:

- making the same files
- writing the same commands
- checking the same docs
- fixing the same annoying setup details
- deciding the same tool choices again even though I already know what I want

That is dumb.

The question I asked myself before writing this template:

[![XKCD 1205 - Is It Worth the Time?](https://imgs.xkcd.com/comics/is_it_worth_the_time.png)](https://xkcd.com/1205/)

*[XKCD 1205](https://xkcd.com/1205/) - on whether automating repetitive work is worth the upfront effort.*

<details>
<summary>spoiler</summary>

yes

</details>

Then, naturally:

[![XKCD 974 - The General Problem](https://imgs.xkcd.com/comics/the_general_problem.png)](https://xkcd.com/974/)

*[XKCD 974](https://xkcd.com/974/) - the developer instinct to solve the fully general version of a specific problem instead of just doing the specific thing.*

The point of a project template is not magic. It is just refusing to redo boring work
badly.

So this template makes the boring decisions once and keeps them out of the way.

---

## What gets generated

Every generated project includes:

- [FastAPI](https://fastapi.tiangolo.com/)
- [uv](https://docs.astral.sh/uv/)
- [ruff](https://docs.astral.sh/ruff/)
- [pyright](https://github.com/microsoft/pyright)
- [pytest](https://docs.pytest.org/)
- [just](https://github.com/casey/just)
- [pydantic-settings](https://docs.pydantic.dev/latest/concepts/pydantic_settings/)
- [GitHub Actions](https://github.com/features/actions)
- a health endpoint
- a small test setup
- a `pyproject.toml`
- a generated `README.md`

If you enable a database, it also includes:

- [SQLModel](https://sqlmodel.tiangolo.com/)
- [Alembic](https://alembic.sqlalchemy.org/)
- a basic model setup
- migration commands

If you enable auth, it also includes:

- JWT auth using [FastAPI's OAuth2 password flow](https://fastapi.tiangolo.com/tutorial/security/oauth2-jwt/)
- password hashing with [`pwdlib`](https://frankie567.github.io/pwdlib/)
- register / login / me routes

If you choose PostgreSQL, it also includes:

- a `docker-compose.yml` with a local postgres service
- `just db`, `just db-stop`, and `just db-logs`

If you enable [Docker](https://www.docker.com/) for the app, it also includes:

- a `Dockerfile`
- an app service in `docker-compose.yml`

---

## What is fixed

These choices are not configurable:

- [FastAPI](https://fastapi.tiangolo.com/)
- [SQLModel](https://sqlmodel.tiangolo.com/) when a database is enabled
- [Alembic](https://alembic.sqlalchemy.org/) when a database is enabled
- [uv](https://docs.astral.sh/uv/)
- [ruff](https://docs.astral.sh/ruff/)
- [pyright](https://github.com/microsoft/pyright)
- [pytest](https://docs.pytest.org/)
- [just](https://github.com/casey/just)
- [GitHub Actions](https://github.com/features/actions)

If you do not want these specific choices, this is the wrong template for you. Popular alternatives include:

- The official **[full-stack-fastapi-template](https://github.com/fastapi/full-stack-fastapi-template)** (full-featured with React frontend, by the FastAPI team)
- **[s3rius/FastAPI-template](https://github.com/s3rius/FastAPI-template)** (highly configurable with multiple ORMs and databases)
- **[jlevy/simple-modern-uv](https://github.com/jlevy/simple-modern-uv)** (minimal, modern Python + uv template)
- **[fastapi-practices/fastapi-best-architecture](https://github.com/fastapi-practices/fastapi-best-architecture)** (enterprise-style architecture with Celery, etc.)

That is fine. Use something else, or fork this and change it.

---

## What you choose

The template only asks for the things that actually change the project:

- `database`: `none`, `sqlite`, or `postgres`
- `auth`: `none` or `jwt`
- `docker`: `true` or `false`

---

## What the generated project looks like

A typical generated project looks like this:

```text
project/
├── app/
│   ├── main.py
│   ├── config.py
│   ├── errors.py
│   ├── routers/
│   │   └── health.py
│   ├── db.py
│   ├── dependencies.py
│   ├── models.py
│   └── auth/
│       ├── models.py
│       ├── schemas.py
│       ├── utils.py
│       ├── dependencies.py
│       └── routes.py
├── tests/
├── alembic/
├── .github/workflows/ci.yml
├── .env.example
├── .python-version
├── justfile
├── pyproject.toml
├── README.md
└── docker-compose.yml
```

The exact files depend on the options you chose.

---

## Commands in generated projects

Always available:

```bash
just install
just dev
just test
just lint
just fmt
just typecheck
just check
```

If the project uses a database:

```bash
just revision "message"
just migrate
just downgrade
```

If the project uses PostgreSQL:

```bash
just db
just db-stop
just db-logs
```

If the project includes app [Docker](https://www.docker.com/) support:

```bash
just up
just down
just logs
```

---

## The DIY part

This template does not eliminate thinking. It just removes setup repetition.

You still have to do the real work yourself.

That includes:

- deciding your actual domain model
- writing real routes
- designing your schema properly
- reviewing generated migrations before applying them
- changing defaults that are wrong for your app
- setting a real `SECRET_KEY`
- deciding how you want to deploy
- deciding whether you really want JWT auth or something else
- organizing the code further if the project grows
- deleting parts you do not need

If you picked auth, you should understand the auth code.

If you picked a database, you should understand the models and migrations.

If you picked [Docker](https://www.docker.com/), you should understand what the
container is doing.

The template gives you a working starting point. It does not absolve you from knowing
what you are running.

That would be a stupid way to build software.

---

## A few decisions worth mentioning

### FastAPI

This follows the [FastAPI docs](https://fastapi.tiangolo.com/) fairly closely,
especially around:

- [project entrypoint](https://fastapi.tiangolo.com/tutorial/first-steps/)
- [routers](https://fastapi.tiangolo.com/tutorial/bigger-applications/)
- [CORS](https://fastapi.tiangolo.com/tutorial/cors/)
- [testing](https://fastapi.tiangolo.com/tutorial/testing/)
- [OAuth2 password flow](https://fastapi.tiangolo.com/tutorial/security/oauth2-jwt/)
- [JWT auth](https://fastapi.tiangolo.com/tutorial/security/oauth2-jwt/)

### SQLModel

I like [SQLModel](https://sqlmodel.tiangolo.com/), so it is the default when a database
is enabled.

This means there is no ORM choice in the template. If I wanted plain
[SQLAlchemy](https://www.sqlalchemy.org/) instead, I would use a different template.

### Sync DB sessions

This uses sync [SQLModel](https://sqlmodel.tiangolo.com/) sessions, the default in the
official [FastAPI + SQLModel docs](https://fastapi.tiangolo.com/tutorial/sql-databases/).
FastAPI [runs sync dependencies in a threadpool](https://fastapi.tiangolo.com/async/#dependencies),
so this works fine for most backends.

SQLModel does support async, but the official async documentation is still minimal
(it is listed as a planned feature in the [Advanced User Guide](https://sqlmodel.tiangolo.com/advanced/)).
It also adds real complexity (extra drivers, `greenlet`, and frequent `MissingGreenlet` errors with lazy loading).

If you need async support, swap `create_engine` to
[`create_async_engine`](https://docs.sqlalchemy.org/en/20/orm/extensions/asyncio.html#sqlalchemy.ext.asyncio.create_async_engine)
and `Session` to
[`AsyncSession`](https://docs.sqlalchemy.org/en/20/orm/extensions/asyncio.html#sqlalchemy.ext.asyncio.AsyncSession)
(from `sqlmodel.ext.asyncio`). The rest of the app stays mostly the same.

### Alembic

[Alembic](https://alembic.sqlalchemy.org/) is included and configured so migrations
work immediately.

That does **not** mean you should blindly trust autogenerated migrations. Read them.

### No custom logging

There is no logging setup in the template beyond what
[FastAPI](https://fastapi.tiangolo.com/) and the server already do.

### No Redis, Celery, Sentry, etc.

Not because those tools are bad. They just do not belong in the base template I want.

If a project needs them, add them:
[YAGNI](https://martinfowler.com/bliki/Yagni.html).

---

## Updating generated projects

Because this uses [Copier](https://copier.readthedocs.io/), generated projects can be
updated later:

```bash
copier update --trust
```

I care about this mostly because I want to keep using the template myself and pull
improvements back into projects created from it.

If you use the template too, you can do the same.

[Copier update docs](https://copier.readthedocs.io/en/latest/updating/)

---

## Useful references

These are the main docs this template is based on:

- [FastAPI](https://fastapi.tiangolo.com/)
- [FastAPI SQL databases tutorial](https://fastapi.tiangolo.com/tutorial/sql-databases/)
- [FastAPI security tutorial](https://fastapi.tiangolo.com/tutorial/security/oauth2-jwt/)
- [FastAPI Docker docs](https://fastapi.tiangolo.com/deployment/docker/)
- [SQLModel](https://sqlmodel.tiangolo.com/)
- [uv](https://docs.astral.sh/uv/)
- [Ruff](https://docs.astral.sh/ruff/)
- [Copier](https://copier.readthedocs.io/)
- [just](https://just.systems/man/en/)
- [Polar backend inspiration](https://github.com/polarsource/polar/tree/main/server)

---

## If you use it

Fork it. Change it. Remove things you do not like.

## Contributing

This is mainly a personal template that I open-sourced. Issues, PRs, and suggestions are welcome, especially if you find bugs or have ideas that would make the defaults better.

## License

This template is licensed under the MIT License. See the [LICENSE](LICENSE) file for details.