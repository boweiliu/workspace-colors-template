"""Install the bundled color picker in its own local repository, then run it."""

import argparse
import os
import shutil
import subprocess
import tempfile
from pathlib import Path


def prepare(root: Path, bin_dir: Path) -> tuple[Path, Path]:
    source = root / "template_sources" / "workspace_colors"
    installed = root / ".external_worktrees" / "workspace-colors"
    installed.parent.mkdir(exist_ok=True)
    created = not installed.exists()
    if created:
        with tempfile.TemporaryDirectory(
            prefix=".install-workspace-colors-", dir=installed.parent
        ) as temp:
            tree = Path(temp) / "workspace-colors"
            shutil.copytree(source, tree)
            subprocess.run(["git", "init", "-q", "-b", "main"], cwd=tree, check=True)
            subprocess.run(["git", "add", "."], cwd=tree, check=True)
            subprocess.run(
                [
                    "git",
                    "-c",
                    "core.hooksPath=.git/hooks",
                    "-c",
                    "user.name=Workspace Colors template",
                    "-c",
                    "user.email=workspace-colors@users.noreply.github.com",
                    "commit",
                    "-qm",
                    "Install Workspace Colors",
                ],
                cwd=tree,
                check=True,
            )
            tree.rename(installed)
    executable = bin_dir / "workspace-colors"
    if created or not executable.is_file():
        subprocess.run(
            ["uv", "tool", "install", "-e", str(installed), "--reinstall"],
            check=True,
            cwd=root,
        )
    return installed, executable


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--prepare-only",
        action="store_true",
        help="Install the app without starting it.",
    )
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[3]
    bin_dir = Path(os.environ.get("UV_TOOL_BIN_DIR", "/home/user/.local/bin"))
    installed, executable = prepare(root, bin_dir)
    if args.prepare_only:
        print(executable)
        return
    port = os.environ.get("WORKSPACE_COLORS_PORT", "8521")
    if not port.isdecimal() or not (1 <= int(port) <= 65535):
        raise SystemExit("WORKSPACE_COLORS_PORT must be a TCP port.")
    subprocess.run(
        [
            "python3",
            "system/scripts/forward_port.py",
            "--manifest",
            str(installed / "app.toml"),
            "--url",
            f"http://127.0.0.1:{port}",
        ],
        check=True,
        cwd=root,
    )
    os.chdir(root)
    os.execv(executable, [str(executable)])


if __name__ == "__main__":
    main()
