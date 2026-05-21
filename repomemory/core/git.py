from __future__ import annotations

import subprocess
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class GitHistory:
    """Signals extracted from git history."""

    available: bool = False
    branch: str | None = None
    commit_count: int = 0
    recent_commits: list[str] = field(default_factory=list)
    hot_paths: list[str] = field(default_factory=list)
    active_directories: list[str] = field(default_factory=list)
    notes: list[str] = field(default_factory=list)


class GitAnalyzer:
    def __init__(self, root: Path, *, days: int = 90, max_commits: int = 20) -> None:
        self.root = root.resolve()
        self.days = days
        self.max_commits = max_commits

    def analyze(self) -> GitHistory:
        if not self._is_git_repo():
            return GitHistory(
                available=False,
                notes=["No git repository detected — history section skipped."],
            )

        branch = self._run(["git", "branch", "--show-current"])
        commits = self._recent_commits()
        hot_paths, active_dirs = self._hot_paths()

        notes: list[str] = []
        if hot_paths:
            top = hot_paths[0].split(" (")[0]
            notes.append(f"Most active path recently: `{top}`")
        if active_dirs:
            notes.append(f"Active areas: {', '.join(active_dirs[:5])}")

        return GitHistory(
            available=True,
            branch=branch or None,
            commit_count=len(commits),
            recent_commits=commits,
            hot_paths=hot_paths,
            active_directories=active_dirs,
            notes=notes,
        )

    def _is_git_repo(self) -> bool:
        result = self._run(["git", "rev-parse", "--is-inside-work-tree"])
        return result == "true"

    def _recent_commits(self) -> list[str]:
        since = f"--since={self.days}.days"
        raw = self._run(
            ["git", "log", since, f"-{self.max_commits}", "--oneline", "--no-decorate"],
            allow_empty=True,
        )
        if not raw:
            raw = self._run(
                ["git", "log", f"-{self.max_commits}", "--oneline", "--no-decorate"],
                allow_empty=True,
            )
        return [line.strip() for line in raw.splitlines() if line.strip()]

    def _hot_paths(self) -> tuple[list[str], list[str]]:
        counter: Counter[str] = Counter()
        dir_counter: Counter[str] = Counter()

        for extra in (
            ["--since", f"{self.days}.days"],
            ["-n", "50"],
            ["-n", "100"],
        ):
            self._accumulate_numstat(extra, counter, dir_counter)
            if counter:
                break

        if not counter:
            self._accumulate_name_only(counter, dir_counter)

        hot_paths = [f"`{path}` ({count} touches)" for path, count in counter.most_common(12)]
        active_dirs = [f"{d} ({c})" for d, c in dir_counter.most_common(8)]
        return hot_paths, active_dirs

    def _accumulate_numstat(
        self,
        extra: list[str],
        counter: Counter[str],
        dir_counter: Counter[str],
    ) -> None:
        raw = self._run(
            ["git", "log", *extra, "--numstat", "--pretty=format:", "--no-merges"],
            allow_empty=True,
        )
        for line in raw.splitlines():
            parts = line.split("\t")
            if len(parts) != 3:
                continue
            path = parts[2].strip()
            if not path or path == "-" or path.startswith("."):
                continue
            counter[path] += 1
            segments = Path(path).parts
            if len(segments) >= 2:
                dir_counter[str(Path(segments[0]) / segments[1])] += 1
            elif segments:
                dir_counter[segments[0]] += 1

    def _accumulate_name_only(
        self,
        counter: Counter[str],
        dir_counter: Counter[str],
    ) -> None:
        raw = self._run(
            ["git", "log", "-n", "50", "--name-only", "--pretty=format:", "--no-merges"],
            allow_empty=True,
        )
        for line in raw.splitlines():
            path = line.strip()
            if not path or path.startswith("."):
                continue
            counter[path] += 1
            parts = Path(path).parts
            if len(parts) >= 2:
                dir_counter[str(Path(parts[0]) / parts[1])] += 1
            elif parts:
                dir_counter[parts[0]] += 1

    def _run(self, cmd: list[str], *, allow_empty: bool = False) -> str:
        try:
            result = subprocess.run(
                cmd,
                cwd=self.root,
                capture_output=True,
                text=True,
                timeout=30,
                check=False,
            )
        except (OSError, subprocess.TimeoutExpired):
            return ""
        if result.returncode != 0 and not allow_empty:
            return ""
        return result.stdout.strip()
