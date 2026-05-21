from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


@dataclass
class GitPolicyResult:
    memory_ignored: bool
    memory_tracked: bool
    cursor_rule_tracked: bool | None
    messages: list[str]


def check_git_policy(repo_root: Path) -> GitPolicyResult:
    messages: list[str] = []
    gitignore = repo_root / ".gitignore"
    memory_ignored = False
    if gitignore.exists():
        text = gitignore.read_text(encoding="utf-8", errors="ignore")
        memory_ignored = any(
            line.strip() in (".memory/", ".memory", "/.memory/", "/.memory")
            for line in text.splitlines()
            if line.strip() and not line.strip().startswith("#")
        )

    memory_tracked = False
    cursor_tracked = None
    if (repo_root / ".git").exists():
        memory_tracked = _path_tracked(repo_root, ".memory")
        cursor_tracked = _path_tracked(repo_root, ".cursor/rules/repomemory.mdc")

    if not memory_ignored:
        messages.append(
            "Add `.memory/` to .gitignore — memory is machine-local and should be regenerated."
        )
    if memory_tracked:
        messages.append(
            "`.memory/` is tracked by git — consider `git rm -r --cached .memory` and add to .gitignore."
        )
    if cursor_tracked is False:
        messages.append(
            "Consider committing `.cursor/rules/repomemory.mdc` so the team shares Cursor context."
        )

    return GitPolicyResult(
        memory_ignored=memory_ignored,
        memory_tracked=memory_tracked,
        cursor_rule_tracked=cursor_tracked,
        messages=messages,
    )


def apply_gitignore_memory(repo_root: Path) -> bool:
    gitignore = repo_root / ".gitignore"
    entry = ".memory/"
    if gitignore.exists():
        text = gitignore.read_text(encoding="utf-8")
        if entry in text or ".memory" in text:
            return False
        text = text.rstrip() + f"\n\n# RepoMemory (auto-generated local architectural memory)\n{entry}\n"
    else:
        text = f"# RepoMemory\n{entry}\n"
    gitignore.write_text(text, encoding="utf-8")
    return True


def _path_tracked(repo_root: Path, rel: str) -> bool:
    import subprocess

    try:
        result = subprocess.run(
            ["git", "ls-files", "--error-unmatch", rel],
            cwd=repo_root,
            capture_output=True,
            timeout=10,
        )
        return result.returncode == 0
    except (OSError, subprocess.TimeoutExpired):
        return False
