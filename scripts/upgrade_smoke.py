from __future__ import annotations

import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


def run(command: list[str], cwd: Path) -> None:
    subprocess.run(command, cwd=cwd, check=True)


def commit_all(repo: Path, message: str) -> None:
    run(["git", "add", "."], repo)
    run(["git", "commit", "-m", message], repo)


def configure_git(repo: Path) -> None:
    run(["git", "config", "user.name", "Flint CI"], repo)
    run(["git", "config", "user.email", "ci@example.com"], repo)


def main() -> int:
    root = Path(__file__).resolve().parents[1]
    with tempfile.TemporaryDirectory(prefix="flint-upgrade-smoke-") as tmp:
        workspace = Path(tmp)
        empty_template = workspace / "empty-git-template"
        empty_template.mkdir()

        template_repo = workspace / "template-repo"
        template_repo.mkdir()
        shutil.copy2(root / "copier.yml", template_repo / "copier.yml")
        shutil.copytree(root / "template", template_repo / "template")

        run(["git", "init", f"--template={empty_template}", "-q"], template_repo)
        configure_git(template_repo)
        commit_all(template_repo, "Initial template")
        run(["git", "tag", "v0.1.0"], template_repo)

        project = workspace / "generated"
        run(
            [
                sys.executable,
                "-m",
                "flint.cli",
                "new",
                str(project),
                "--profile",
                "minimal",
                "--template",
                str(template_repo),
                "--vcs-ref",
                "v0.1.0",
                "--quiet",
            ],
            root,
        )
        shutil.copy2(project / ".env.example", project / ".env")
        configure_git(project)
        commit_all(project, "Initial generated project")

        readme_template = template_repo / "template" / "README.md.jinja"
        readme_template.write_text(
            readme_template.read_text(encoding="utf-8") + "\nUpgrade smoke marker.\n",
            encoding="utf-8",
        )
        commit_all(template_repo, "Template update")
        run(["git", "tag", "v0.1.1"], template_repo)

        run(
            [sys.executable, "-m", "flint.cli", "upgrade", str(project)],
            root,
        )
        readme = project / "README.md"
        if "Upgrade smoke marker." not in readme.read_text(encoding="utf-8"):
            raise RuntimeError("Generated project did not receive template update")

    print("Upgrade smoke test passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
