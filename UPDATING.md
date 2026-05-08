# Updating Flint

Flint uses Copier underneath, but the intended generated-project workflow is:

```bash
flint doctor
flint upgrade
just check
```

## Maintainer Workflow

Before releasing template changes:

```bash
uv sync --locked
uv run ruff check .
uv run ruff format --check .
uv run pyright
uv run pytest
```

Then verify generated output:

```bash
uv run flint new /tmp/flint-minimal --profile minimal --template . --vcs-ref HEAD
uv run flint new /tmp/flint-api --profile api --template . --vcs-ref HEAD
uv run flint new /tmp/flint-saas --profile saas --template . --vcs-ref HEAD
```

Inside each generated project:

```bash
cp .env.example .env
uv sync --locked
just check
just openapi
```

Verify the tagged Copier update path:

```bash
uv run python scripts/upgrade_smoke.py
```

For `api` and `saas`, also validate migrations against PostgreSQL:

```bash
just db
just revision "initial"
just migrate
just migration-check
docker compose build
```

## Upgrade Gate

Generated projects keep Copier metadata in `.copier-answers.yml` and Flint metadata
in `.flint.toml`.

`flint upgrade` must:

- require a clean Git tree
- run Copier update
- detect conflict markers
- run `uv sync --locked`
- run `just check`
- print a clear result

## Release Gate

A release is not ready unless:

- Flint root lint, format check, typecheck, and tests pass
- `minimal`, `api`, and `saas` generate successfully
- each generated profile passes `uv sync --locked`, `just check`, and `just openapi`
- database profiles pass migration checks
- database profiles build Docker Compose services
- the upgrade path passes
- example repositories are regenerated
- docs and release notes mention tested profiles and breaking changes

Use semantic versioning and Git tags so Copier can detect template updates.

## Publishing Examples

The `publish examples` workflow regenerates:

- `aidrecabrera/flint-example-minimal`
- `aidrecabrera/flint-example-api`
- `aidrecabrera/flint-example-saas`

It runs on published releases and can also be triggered manually with a Git ref. The
workflow needs an `EXAMPLES_TOKEN` repository secret with write access to those example
repositories.
