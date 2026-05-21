from __future__ import annotations

import os
import stat
from pathlib import Path

HOOK_MARKER = "# repomemory-auto-scan"
DEFAULT_REPOMEMORY_HOME = Path(__file__).resolve().parents[2]


def hook_script(*, repomemory_home: Path, use_docker: bool = True) -> str:
    home = str(repomemory_home.resolve())
    if use_docker:
        scan_cmd = (
            f'cd "{home}" && REPO_PATH="$REPO_ROOT" '
            f'docker compose run --rm -T repomemory scan /workspace --no-cursor --quiet 2>/dev/null'
        )
    else:
        scan_cmd = f'repomemory scan "$REPO_ROOT" --no-cursor --quiet 2>/dev/null'

    return f"""#!/bin/sh
{HOOK_MARKER}
# Regenerate .memory/ after each commit (RepoMemory v0.4)
REPO_ROOT=$(git rev-parse --show-toplevel 2>/dev/null) || exit 0
export REPO_ROOT
{scan_cmd} || true
"""


def install_post_commit_hook(
    repo_root: Path,
    *,
    repomemory_home: Path | None = None,
    use_docker: bool = True,
    force: bool = False,
) -> Path:
    repo_root = repo_root.resolve()
    hooks_dir = repo_root / ".git" / "hooks"
    if not hooks_dir.is_dir():
        raise FileNotFoundError(f"Not a git repository: {repo_root}")

    hook_path = hooks_dir / "post-commit"
    home = repomemory_home or Path(os.environ.get("REPOMEMORY_HOME", DEFAULT_REPOMEMORY_HOME))

    if hook_path.exists() and not force:
        existing = hook_path.read_text(encoding="utf-8", errors="ignore")
        if HOOK_MARKER in existing:
            return hook_path
        # Append our block if foreign hook exists
        content = existing.rstrip() + "\n\n" + hook_script(repomemory_home=home, use_docker=use_docker)
    else:
        content = hook_script(repomemory_home=home, use_docker=use_docker)

    hook_path.write_text(content, encoding="utf-8")
    hook_path.chmod(hook_path.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)
    return hook_path


def uninstall_post_commit_hook(repo_root: Path) -> bool:
    hook_path = repo_root.resolve() / ".git" / "hooks" / "post-commit"
    if not hook_path.exists():
        return False
    text = hook_path.read_text(encoding="utf-8", errors="ignore")
    if HOOK_MARKER not in text:
        return False
    if text.strip().startswith(HOOK_MARKER):
        hook_path.unlink()
        return True
    # Remove only our block (simple: rewrite without marker lines)
    lines = [ln for ln in text.splitlines() if HOOK_MARKER not in ln and "REPOMEMORY" not in ln]
    remaining = "\n".join(lines).strip()
    if remaining:
        hook_path.write_text(remaining + "\n", encoding="utf-8")
    else:
        hook_path.unlink()
    return True
