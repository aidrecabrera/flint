from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tomllib
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path

import copier
from copier.errors import CopierError

DEFAULT_TEMPLATE = "gh:aidrecabrera/flint"
PROFILE_CHOICES = ("minimal", "api", "saas")


@dataclass(frozen=True)
class Profile:
    name: str
    description: str
    database: str
    auth: str


PROFILES = {
    "minimal": Profile(
        name="minimal",
        description="FastAPI, uv, Ruff, Pyright, pytest, settings, health, CI.",
        database="none",
        auth="none",
    ),
    "api": Profile(
        name="api",
        description="Minimal plus PostgreSQL, SQLModel, Alembic, and Docker Compose.",
        database="postgres",
        auth="none",
    ),
    "saas": Profile(
        name="saas",
        description="API plus users, JWT auth, sessions, permissions, and auth tests.",
        database="postgres",
        auth="jwt",
    ),
}


@dataclass
class CheckResult:
    name: str
    ok: bool
    detail: str


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return args.handler(args)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="flint",
        description="Create, check, and upgrade Flint FastAPI backend projects.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    new_parser = subparsers.add_parser("new", help="Generate a new FastAPI backend")
    new_parser.add_argument("path", help="Destination directory for the new project")
    new_parser.add_argument(
        "--profile",
        choices=PROFILE_CHOICES,
        default="api",
        help="Official Flint profile to generate",
    )
    new_parser.add_argument("--name", help="Project name shown in generated metadata")
    new_parser.add_argument(
        "--package-name",
        help="Python package/import name for generated metadata",
    )
    new_parser.add_argument("--description", default="", help="Project description")
    new_parser.add_argument("--author", default="", help="Project author")
    new_parser.add_argument(
        "--python",
        "--python-version",
        dest="python_version",
        default="3.12",
        choices=("3.12", "3.13", "3.14"),
        help="Python version for the generated project",
    )
    new_parser.add_argument(
        "--template",
        default=os.environ.get("FLINT_TEMPLATE", DEFAULT_TEMPLATE),
        help="Copier template source. Defaults to the published Flint template.",
    )
    new_parser.add_argument(
        "--vcs-ref",
        help="Template Git ref to render, such as a release tag",
    )
    new_parser.add_argument(
        "--no-git",
        action="store_true",
        help="Do not initialize a Git repository in the generated project",
    )
    new_parser.add_argument(
        "--overwrite",
        action="store_true",
        help="Overwrite existing files at the destination",
    )
    new_parser.add_argument(
        "--quiet",
        action="store_true",
        help="Suppress non-error output",
    )
    new_parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Preview the copy operation without writing files",
    )
    new_parser.add_argument(
        "--trust",
        action="store_true",
        default=True,
        help="Allow Flint template tasks. Enabled by default for Flint templates.",
    )
    new_parser.add_argument(
        "--skip-tasks",
        action="store_true",
        help="Render files without running template setup tasks",
    )
    new_parser.set_defaults(handler=new_command)

    profiles_parser = subparsers.add_parser(
        "profiles",
        help="List official Flint profiles",
    )
    profiles_parser.set_defaults(handler=profiles_command)

    doctor_parser = subparsers.add_parser(
        "doctor",
        help="Check a generated Flint project",
    )
    doctor_parser.add_argument(
        "path",
        nargs="?",
        default=".",
        help="Generated project directory to inspect",
    )
    doctor_parser.set_defaults(handler=doctor_command)

    upgrade_parser = subparsers.add_parser(
        "upgrade",
        help="Safely update a generated Flint project from its template",
    )
    upgrade_parser.add_argument(
        "path",
        nargs="?",
        default=".",
        help="Generated project directory to update",
    )
    upgrade_parser.add_argument(
        "--skip-check",
        action="store_true",
        help="Run Copier update but skip the final just check",
    )
    upgrade_parser.set_defaults(handler=upgrade_command)

    check_parser = subparsers.add_parser(
        "check",
        help="Run the generated project's standard checks",
    )
    check_parser.add_argument(
        "path",
        nargs="?",
        default=".",
        help="Generated project directory to check",
    )
    check_parser.set_defaults(handler=check_command)

    info_parser = subparsers.add_parser(
        "info",
        help="Show Flint metadata for a generated project",
    )
    info_parser.add_argument(
        "path",
        nargs="?",
        default=".",
        help="Generated project directory to inspect",
    )
    info_parser.set_defaults(handler=info_command)

    return parser


def new_command(args: argparse.Namespace) -> int:
    destination = Path(args.path).expanduser()
    profile = PROFILES[args.profile]
    project_name = (
        args.name or destination.name.replace("-", " ").replace("_", " ").title()
    )
    package_name = args.package_name or destination.name.replace("-", "_")

    data = {
        "profile": profile.name,
        "project_name": project_name,
        "project_slug": destination.name,
        "package_name": package_name,
        "description": args.description,
        "author": args.author,
        "python_version": args.python_version,
        "database": profile.database,
        "auth": profile.auth,
        "init_git": not args.no_git,
    }
    try:
        copier.run_copy(
            args.template,
            destination,
            data=data,
            defaults=True,
            overwrite=args.overwrite,
            pretend=args.dry_run,
            quiet=args.quiet,
            vcs_ref=args.vcs_ref,
            unsafe=args.trust,
            skip_tasks=args.skip_tasks,
        )
    except CopierError as exc:
        print(f"flint new failed: {exc}", file=sys.stderr)
        return 1

    if args.quiet:
        return 0

    print(f"Created {profile.name} project at {destination}")
    print("Next steps:")
    print(f"  cd {destination}")
    print("  cp .env.example .env")
    if profile.database == "postgres":
        print("  just db")
    print("  just dev")
    return 0


def profiles_command(args: argparse.Namespace) -> int:
    for profile in PROFILES.values():
        print(f"{profile.name:8} {profile.description}")
    return 0


def doctor_command(args: argparse.Namespace) -> int:
    project = Path(args.path).expanduser().resolve()
    results = run_doctor(project)
    for result in results:
        marker = "ok" if result.ok else "fail"
        print(f"{marker:4} {result.name}: {result.detail}")
    return 0 if all(result.ok for result in results) else 1


def upgrade_command(args: argparse.Namespace) -> int:
    project = Path(args.path).expanduser().resolve()
    clean = check_clean_git_tree(project)
    if not clean.ok:
        print(f"fail clean git tree: {clean.detail}", file=sys.stderr)
        return 1

    preflight = run_upgrade_preflight(project)
    failed = [result for result in preflight if not result.ok]
    if failed:
        print("fail upgrade preflight:", file=sys.stderr)
        for result in failed:
            print(f"  {result.name}: {result.detail}", file=sys.stderr)
        return 1

    update_check = check_copier_update(project)
    marker = "ok" if update_check.ok else "info"
    print(f"{marker:4} {update_check.name}: {update_check.detail}")

    try:
        copier.run_update(project, defaults=True, overwrite=True, unsafe=True)
    except CopierError as exc:
        print(f"flint upgrade failed: {exc}", file=sys.stderr)
        return 1

    conflicts = find_conflict_markers(project)
    if conflicts:
        print("fail conflict markers found:", file=sys.stderr)
        for path in conflicts:
            print(f"  {path}", file=sys.stderr)
        return 1

    if not args.skip_check:
        sync = run_command(["uv", "sync", "--locked"], project)
        if sync.returncode != 0:
            return sync.returncode
        if (project / "alembic.ini").exists():
            migration_check = run_command(["just", "migration-check"], project)
            if migration_check.returncode != 0:
                return migration_check.returncode
        check = run_command(["just", "check"], project)
        if check.returncode != 0:
            return check.returncode

    print("Upgrade complete")
    return 0


def check_command(args: argparse.Namespace) -> int:
    project = Path(args.path).expanduser().resolve()
    result = run_command(["just", "check"], project)
    return result.returncode


def info_command(args: argparse.Namespace) -> int:
    project = Path(args.path).expanduser().resolve()
    metadata = project / ".flint.toml"
    if not metadata.exists():
        print("No .flint.toml found", file=sys.stderr)
        return 1
    print(metadata.read_text(encoding="utf-8").strip())
    return 0


def run_doctor(project: Path) -> list[CheckResult]:
    results = [
        check_project_files(project),
        check_template_metadata(project),
        check_python_version(project),
        check_tool("uv"),
        check_tool("just"),
        check_clean_git_tree(project),
        check_lockfile(project),
        check_env_file(project),
        check_unsafe_defaults(project),
        check_dependency_sync(project),
        check_copier_update(project),
        check_generated_command(project, "lint", ["just", "lint"]),
        check_generated_command(project, "typecheck", ["just", "typecheck"]),
        check_generated_command(project, "tests", ["just", "test"]),
        check_docker(project),
    ]
    if (project / "alembic.ini").exists():
        results.append(
            check_generated_command(
                project,
                "migrations",
                ["just", "migration-check"],
            )
        )
    return results


def run_upgrade_preflight(project: Path) -> list[CheckResult]:
    results = [
        check_project_files(project),
        check_template_metadata(project),
        check_env_file(project),
        check_unsafe_defaults(project),
        check_lockfile(project),
        check_dependency_sync(project),
        check_docker(project),
    ]
    if (project / "alembic.ini").exists():
        results.append(
            check_generated_command(
                project,
                "migrations",
                ["just", "migration-check"],
            )
        )
    return results


def check_project_files(project: Path) -> CheckResult:
    required = [
        ".copier-answers.yml",
        ".flint.toml",
        "pyproject.toml",
        "justfile",
        "app/main.py",
    ]
    missing = [name for name in required if not (project / name).exists()]
    if missing:
        return CheckResult("project files", False, f"missing {', '.join(missing)}")
    return CheckResult("project files", True, "looks like a Flint project")


def check_template_metadata(project: Path) -> CheckResult:
    metadata = project / ".flint.toml"
    answers = project / ".copier-answers.yml"
    if not metadata.exists():
        return CheckResult("template metadata", False, ".flint.toml is missing")
    if not answers.exists():
        return CheckResult("template metadata", False, ".copier-answers.yml is missing")

    data = tomllib.loads(metadata.read_text(encoding="utf-8"))
    profile = data.get("profile", "unknown")
    version = data.get("version", "unknown")
    return CheckResult(
        "template metadata",
        True,
        f"profile={profile}, flint={version}",
    )


def check_python_version(project: Path) -> CheckResult:
    python_version = project / ".python-version"
    if not python_version.exists():
        return CheckResult("python version", False, ".python-version is missing")
    expected = python_version.read_text(encoding="utf-8").strip()
    current = f"{sys.version_info.major}.{sys.version_info.minor}"
    if current != expected:
        return CheckResult(
            "python version",
            False,
            f"current Python {current}, project expects {expected}",
        )
    return CheckResult("python version", True, expected)


def check_tool(name: str) -> CheckResult:
    path = shutil.which(name)
    if path is None:
        return CheckResult(name, False, "not installed or not on PATH")
    return CheckResult(name, True, path)


def check_clean_git_tree(project: Path) -> CheckResult:
    git_dir = project / ".git"
    if not git_dir.exists():
        return CheckResult("clean git tree", False, "not a git repository")
    result = run_command(["git", "status", "--porcelain"], project, capture=True)
    if result.returncode != 0:
        return CheckResult("clean git tree", False, "git status failed")
    output = result.stdout.strip()
    if output:
        return CheckResult("clean git tree", False, "uncommitted changes present")
    return CheckResult("clean git tree", True, "clean")


def check_env_file(project: Path) -> CheckResult:
    example = project / ".env.example"
    env = project / ".env"
    if not example.exists():
        return CheckResult("environment", False, ".env.example is missing")
    if not env.exists():
        return CheckResult("environment", False, ".env is missing")

    missing = sorted(parse_env_keys(example) - parse_env_keys(env))
    if missing:
        return CheckResult("environment", False, f"missing {', '.join(missing)}")
    return CheckResult("environment", True, ".env contains expected keys")


def check_unsafe_defaults(project: Path) -> CheckResult:
    env = project / ".env"
    if not env.exists():
        return CheckResult("unsafe defaults", False, ".env is missing")

    values = parse_env_values(env)
    unsafe: list[str] = []
    if values.get("APP_ENV") == "production" and values.get("DEBUG") == "true":
        unsafe.append("DEBUG=true in production")
    if values.get("SECRET_KEY") in {
        "change-me-before-deploying-use-a-real-secret",
        "change-me-before-deploying",
        "changeme",
        "",
    }:
        unsafe.append("SECRET_KEY is still default")
    if values.get("BACKEND_CORS_ORIGINS") in {'["*"]', "*"}:
        unsafe.append("BACKEND_CORS_ORIGINS allows every origin")
    if values.get("APP_ENV") == "production" and values.get("COOKIE_SECURE") != "true":
        unsafe.append("COOKIE_SECURE must be true in production")
    if (
        values.get("APP_ENV") == "production"
        and values.get("COOKIE_SAMESITE") == "none"
        and values.get("COOKIE_SECURE") != "true"
    ):
        unsafe.append("COOKIE_SAMESITE=none requires COOKIE_SECURE=true")
    if (
        values.get("APP_ENV") == "production"
        and "DATABASE_URL" in values
        and re.search(
            r"@(localhost|127\.0\.0\.1):|//[^/]*localhost", values["DATABASE_URL"]
        )
    ):
        unsafe.append("DATABASE_URL points at localhost in production")

    if unsafe:
        return CheckResult("unsafe defaults", False, "; ".join(unsafe))
    return CheckResult("unsafe defaults", True, "no obvious unsafe defaults")


def check_lockfile(project: Path) -> CheckResult:
    if not (project / "uv.lock").exists():
        return CheckResult("lockfile", False, "uv.lock is missing")
    return CheckResult("lockfile", True, "uv.lock present")


def check_dependency_sync(project: Path) -> CheckResult:
    result = run_command(["uv", "sync", "--locked", "--dry-run"], project, capture=True)
    if result.returncode != 0:
        return CheckResult(
            "dependency sync", False, "uv sync --locked --dry-run failed"
        )
    return CheckResult("dependency sync", True, "lockfile can sync")


def check_generated_command(
    project: Path,
    name: str,
    command: Sequence[str],
) -> CheckResult:
    result = run_command(command, project, capture=True)
    if result.returncode != 0:
        return CheckResult(name, False, f"{' '.join(command)} failed")
    return CheckResult(name, True, f"{' '.join(command)} passed")


def check_copier_update(project: Path) -> CheckResult:
    result = run_command(
        ["copier", "check-update", "--output-format", "json", str(project)],
        project,
        capture=True,
    )
    if result.returncode not in {0, 2}:
        return CheckResult("template update", False, "could not check template updates")
    try:
        data = json.loads(result.stdout)
    except json.JSONDecodeError:
        if result.returncode == 2:
            return CheckResult("template update", False, "template update available")
        return CheckResult("template update", True, "no update reported")

    if data.get("update_available") is True:
        current = data.get("current_version", "unknown")
        latest = data.get("latest_version", "unknown")
        return CheckResult(
            "template update",
            False,
            f"template update available: {current} -> {latest}",
        )
    return CheckResult("template update", True, "no update reported")


def check_docker(project: Path) -> CheckResult:
    compose = project / "docker-compose.yml"
    if not compose.exists():
        return CheckResult("docker", True, "not used by this profile")
    if shutil.which("docker") is None:
        return CheckResult("docker", False, "docker is not installed or not on PATH")
    result = run_command(["docker", "compose", "ps"], project, capture=True)
    if result.returncode != 0:
        return CheckResult("docker", False, "docker compose is not available")
    return CheckResult("docker", True, "docker compose is available")


def find_conflict_markers(project: Path) -> list[Path]:
    conflicts: list[Path] = []
    ignored_dirs = {".git", ".venv", ".ruff_cache", ".pytest_cache"}
    for path in project.rglob("*"):
        if not path.is_file() or any(part in ignored_dirs for part in path.parts):
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        if "<<<<<<<" in text or ">>>>>>>" in text:
            conflicts.append(path.relative_to(project))
    return conflicts


def parse_env_keys(path: Path) -> set[str]:
    return set(parse_env_values(path))


def parse_env_values(path: Path) -> dict[str, str]:
    values: dict[str, str] = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#") or "=" not in stripped:
            continue
        key, value = stripped.split("=", 1)
        values[key.strip()] = value.strip().strip('"').strip("'")
    return values


def run_command(
    command: Sequence[str],
    cwd: Path,
    *,
    capture: bool = False,
) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        command,
        cwd=cwd,
        text=True,
        stdout=subprocess.PIPE if capture else None,
        stderr=subprocess.PIPE if capture else None,
        check=False,
    )


if __name__ == "__main__":
    raise SystemExit(main())
