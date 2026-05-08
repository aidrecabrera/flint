import subprocess
from collections.abc import Sequence
from pathlib import Path

from pytest import MonkeyPatch

import flint.cli as cli
from flint.cli import (
    PROFILES,
    build_parser,
    check_python_version,
    check_template_metadata,
    check_unsafe_defaults,
    parse_env_keys,
    parse_env_values,
    run_upgrade_preflight,
)


def test_profiles_are_the_official_three() -> None:
    assert set(PROFILES) == {"minimal", "api", "saas"}
    assert PROFILES["minimal"].database == "none"
    assert PROFILES["api"].database == "postgres"
    assert PROFILES["saas"].auth == "jwt"


def test_parse_env_values_ignores_comments_and_blank_lines(tmp_path: Path) -> None:
    env = tmp_path / ".env"
    env.write_text(
        "\n# comment\nDEBUG=true\nSECRET_KEY='change-me-before-deploying'\n",
        encoding="utf-8",
    )

    assert parse_env_values(env) == {
        "DEBUG": "true",
        "SECRET_KEY": "change-me-before-deploying",
    }
    assert parse_env_keys(env) == {"DEBUG", "SECRET_KEY"}


def test_new_command_accepts_product_flags() -> None:
    args = build_parser().parse_args(
        [
            "new",
            "demo-api",
            "--profile",
            "saas",
            "--package-name",
            "demo_api",
            "--python-version",
            "3.13",
            "--vcs-ref",
            "v1.2.3",
            "--no-git",
            "--overwrite",
            "--quiet",
            "--dry-run",
            "--trust",
        ]
    )

    assert args.profile == "saas"
    assert args.package_name == "demo_api"
    assert args.python_version == "3.13"
    assert args.vcs_ref == "v1.2.3"
    assert args.no_git is True
    assert args.overwrite is True
    assert args.quiet is True
    assert args.dry_run is True


def test_template_metadata_check_reads_flint_metadata(tmp_path: Path) -> None:
    (tmp_path / ".flint.toml").write_text(
        'version = "0.1.0"\nprofile = "saas"\n',
        encoding="utf-8",
    )
    (tmp_path / ".copier-answers.yml").write_text(
        "_commit: v0.1.0\n",
        encoding="utf-8",
    )

    result = check_template_metadata(tmp_path)

    assert result.ok is True
    assert result.detail == "profile=saas, flint=0.1.0"


def test_python_version_check_reports_project_version(tmp_path: Path) -> None:
    import sys

    expected = f"{sys.version_info.major}.{sys.version_info.minor}"
    (tmp_path / ".python-version").write_text(expected + "\n", encoding="utf-8")

    result = check_python_version(tmp_path)

    assert result.ok is True
    assert result.detail == expected


def test_unsafe_defaults_check_rejects_insecure_production_cookies(
    tmp_path: Path,
) -> None:
    (tmp_path / ".env").write_text(
        "\n".join(
            [
                "APP_ENV=production",
                "DEBUG=false",
                "BACKEND_CORS_ORIGINS='[\"https://example.com\"]'",
                "COOKIE_SECURE=false",
                "COOKIE_SAMESITE=lax",
            ]
        ),
        encoding="utf-8",
    )

    result = check_unsafe_defaults(tmp_path)

    assert result.ok is False
    assert "COOKIE_SECURE" in result.detail


def test_upgrade_preflight_includes_project_safety_checks(tmp_path: Path) -> None:
    for name in (
        ".copier-answers.yml",
        ".flint.toml",
        ".env.example",
        ".env",
        "pyproject.toml",
        "justfile",
        "uv.lock",
    ):
        (tmp_path / name).write_text("", encoding="utf-8")
    (tmp_path / "app").mkdir()
    (tmp_path / "app" / "main.py").write_text("", encoding="utf-8")
    (tmp_path / ".flint.toml").write_text(
        'version = "0.1.0"\nprofile = "minimal"\n',
        encoding="utf-8",
    )
    (tmp_path / ".env.example").write_text(
        "APP_ENV=production\nCOOKIE_SECURE=true\n",
        encoding="utf-8",
    )
    (tmp_path / ".env").write_text(
        "APP_ENV=production\nCOOKIE_SECURE=false\n",
        encoding="utf-8",
    )

    results = run_upgrade_preflight(tmp_path)

    names = {result.name for result in results}
    assert "environment" in names
    assert "unsafe defaults" in names
    assert "dependency sync" in names
    assert any(
        result.name == "unsafe defaults"
        and result.ok is False
        and "COOKIE_SECURE" in result.detail
        for result in results
    )


def test_copier_update_check_parses_json_update_available(
    tmp_path: Path,
    monkeypatch: MonkeyPatch,
) -> None:
    def fake_run_command(
        command: Sequence[str],
        cwd: Path,
        *,
        capture: bool = False,
    ) -> subprocess.CompletedProcess[str]:
        return subprocess.CompletedProcess(
            command,
            0,
            stdout=(
                '{"update_available": true, '
                '"current_version": "0.1.0", '
                '"latest_version": "0.1.1"}'
            ),
            stderr="",
        )

    monkeypatch.setattr(cli, "run_command", fake_run_command)

    result = cli.check_copier_update(tmp_path)

    assert result.ok is False
    assert result.detail == "template update available: 0.1.0 -> 0.1.1"
