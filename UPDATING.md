# Updating flint

This template exists because I got tired of redoing the same setup work. I'm going to
keep using it, so occasionally I'll change it.

Copier supports updating projects generated from the template, but only if the template
repo is versioned with git tags.

This doc is the workflow I use to change the template and validate that it still works.

---

## Repos involved

There are (optionally) two repos:

- **Template repo** (this repo): the Copier template itself.
- **Downstream project repo** (recommended): a generated project used only for testing
  updates end-to-end. This is the closest thing you get to "CI for the template".

You can test locally without a downstream repo, but having a dedicated downstream repo
makes it harder to fool yourself.

---

## What changes are safe vs risky

**Usually safe**
- README edits
- adding/removing commands in `justfile`
- fixing imports, formatting, lint issues
- updating CI workflow steps

**Risky**
- moving/renaming files (Copier update can conflict)
- changing prompt names (breaks `.copier-answers.yml`)
- changing auth flows (you can create insecure-by-accident templates)
- changing database wiring and alembic setup

If you do risky changes, expect to validate harder and resolve update conflicts.

---

## Step 1: Create a clean test project (local)

If you don't already have a downstream test project:

```bash
rm -rf /tmp/flint-downstream
copier copy gh:aidrecabrera/flint /tmp/flint-downstream --trust
```

For repeatable testing across options, generate a few variants:

```bash
rm -rf /tmp/flint-test-*

# 1) no db
copier copy gh:aidrecabrera/flint /tmp/flint-test-none --trust --defaults \
  -d project_name="flint test none" \
  -d database=none \
  -d docker=false

# 2) sqlite
copier copy gh:aidrecabrera/flint /tmp/flint-test-sqlite --trust --defaults \
  -d project_name="flint test sqlite" \
  -d database=sqlite \
  -d auth=none \
  -d docker=false

# 3) postgres + jwt (no app docker)
copier copy gh:aidrecabrera/flint /tmp/flint-test-postgres-jwt --trust --defaults \
  -d project_name="flint test pg jwt" \
  -d database=postgres \
  -d auth=jwt \
  -d docker=false

# 4) postgres + jwt + app docker
copier copy gh:aidrecabrera/flint /tmp/flint-test-full --trust --defaults \
  -d project_name="flint test full" \
  -d database=postgres \
  -d auth=jwt \
  -d docker=true
```

---

## Step 2: Make template changes

Edit template files under:

```
template/{{ project_slug }}/...
```

Avoid renaming prompt keys in `copier.yml` unless you're willing to break updates.

---

## Step 3: Validate locally (before tagging)

Run a full check in each generated project:

```bash
for d in /tmp/flint-test-*; do
  echo "==> $d"
  cd "$d" || exit 1
  cp -n .env.example .env || true
  uv sync
  uv run ruff check .
  uv run ruff format --check .
  uv run pyright
  uv run pytest
done
```

If postgres is involved, you should also validate migrations against a real postgres:

```bash
cd /tmp/flint-test-postgres-jwt
cp -n .env.example .env || true
just db
just revision "test"
just migrate
```

If that fails, fix the template and regenerate.

---

## Step 4: Commit and tag the template

Copier uses git tags for updates. No tag, no update.

```bash
git add -A
git commit -m "your change summary"
git tag v0.1.1
git push origin main --tags
```

Use whatever versioning you want, but keep tagging consistent.

---

## Step 5: Update a downstream project (the real test)

In a project that was previously generated from the template:

```bash
cd ~/projects/your-project
git status
```

Working tree should be clean, then:

```bash
copier update --trust
```

Then run:

```bash
uv sync
uv run ruff check .
uv run ruff format --check .
uv run pyright
uv run pytest
```

If it breaks here but worked in fresh copies, you probably introduced an update conflict
or a breaking template change.

---

## Step 6: If you maintain a downstream repo, push and let CI confirm

If your downstream project has CI:

```bash
git add -A
git commit -m "Update from flint template"
git push
```

If CI fails, fix the template and repeat.

---

## Notes

### Copier trust

This template uses Copier tasks (`uv lock`, `uv sync`, etc.), so you need `--trust`:

```bash
copier copy gh:aidrecabrera/flint project --trust
copier update --trust
```

### Breaking changes

If you rename questions in `copier.yml`, older generated projects won't have matching
answers and `copier update` will become painful. Avoid it.

### Don't ship insecure auth

If you touch auth code:
- verify password hashing is still using `pwdlib`
- verify the dummy hash timing mitigation is still present
- verify the OAuth2 form flow still works in `/docs`

Use the FastAPI docs as the source of truth:
https://fastapi.tiangolo.com/tutorial/security/oauth2-jwt/