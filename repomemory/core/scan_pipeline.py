from __future__ import annotations

from pathlib import Path

from repomemory.core.diff import diff_against_previous
from repomemory.core.enrich import enrich_analysis
from repomemory.core.git import GitAnalyzer
from repomemory.core.project import ProjectAnalysis
from repomemory.core.scanner import RepositoryScanner
from repomemory.detectors.engine import DetectionEngine
from repomemory.integrations.cursor import CursorIntegration
from repomemory.integrations.git_policy import apply_gitignore_memory, check_git_policy
from repomemory.memory.writer import MemoryWriter


def run_scan(
    root: Path,
    *,
    output: Path = Path(".memory"),
    cursor: bool = True,
    git_days: int = 90,
    no_git: bool = False,
    llm: bool = False,
    llm_model: str | None = None,
    fix_gitignore: bool = False,
) -> tuple[ProjectAnalysis, Path, list[str]]:
    """Run full scan pipeline. Returns analysis, project_md path, policy messages."""
    root = root.resolve()
    memory_dir = (root / output).resolve()

    scan_result = RepositoryScanner(root).scan()
    analysis = DetectionEngine().analyze(root, scan_result)

    if not no_git:
        analysis.git = GitAnalyzer(root, days=git_days).analyze()
    analysis.scan_diff = diff_against_previous(analysis, memory_dir / "meta.json")
    enrich_analysis(root, analysis, use_llm=llm, llm_model=llm_model)

    project_md = MemoryWriter(output_dir=memory_dir).write(analysis)

    if cursor:
        CursorIntegration(root).install()

    policy = check_git_policy(root)
    messages = list(policy.messages)
    if fix_gitignore and not policy.memory_ignored:
        if apply_gitignore_memory(root):
            messages.append("Added `.memory/` to .gitignore")

    return analysis, project_md, messages
