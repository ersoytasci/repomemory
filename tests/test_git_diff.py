import json
from pathlib import Path

from repomemory.core.diff import diff_against_previous
from repomemory.core.git import GitAnalyzer
from repomemory.core.project import ProjectAnalysis, ScanResult
from repomemory.core.scanner import RepositoryScanner
from repomemory.detectors.engine import DetectionEngine
from repomemory.memory.writer import MemoryWriter


def test_git_analyzer_on_self_repo() -> None:
    root = Path(__file__).resolve().parents[1]
    git = GitAnalyzer(root, days=365).analyze()
    assert git.available is True
    assert git.recent_commits or git.branch


def test_scan_diff_detects_framework_change(tmp_path: Path) -> None:
    root = Path(__file__).resolve().parents[1]
    scan = RepositoryScanner(root).scan()
    analysis = DetectionEngine().analyze(root, scan)

    memory = tmp_path / ".memory"
    memory.mkdir()
    (memory / "meta.json").write_text(
        json.dumps(
            {
                "frameworks": ["FakeFramework"],
                "patterns": analysis.patterns,
                "stats": {"files": 1},
                "generated_at": "2020-01-01",
            }
        ),
        encoding="utf-8",
    )

    diff = diff_against_previous(analysis, memory / "meta.json")
    assert diff.has_previous is True
    assert any("Frameworks" in c for c in diff.changes)


def test_writer_includes_history_when_git_available(tmp_path: Path) -> None:
    root = Path(__file__).resolve().parents[1]
    scan = RepositoryScanner(root).scan()
    analysis = DetectionEngine().analyze(root, scan)
    analysis.git = GitAnalyzer(root).analyze()
    analysis.scan_diff = diff_against_previous(analysis, tmp_path / "meta.json")

    out = tmp_path / ".memory"
    MemoryWriter(output_dir=out).write(analysis)

    assert (out / "project.md").exists()
    if analysis.git.available:
        assert (out / "history.md").exists()
        assert "Changes Since Last Scan" in (out / "project.md").read_text(encoding="utf-8")
