from pathlib import Path

from repomemory.core.scanner import RepositoryScanner
from repomemory.detectors.engine import DetectionEngine
from repomemory.memory.writer import MemoryWriter


def test_scan_repomemory_repo(tmp_path: Path) -> None:
    root = Path(__file__).resolve().parents[1]
    scan = RepositoryScanner(root).scan()
    assert scan.total_files > 5

    analysis = DetectionEngine().analyze(root, scan)
    assert "Python project" in analysis.frameworks or "pyproject.toml" in str(
        analysis.scan.manifest_files
    )

    out = tmp_path / ".memory"
    path = MemoryWriter(output_dir=out).write(analysis)
    assert path.exists()
    content = path.read_text(encoding="utf-8")
    assert "# Project Memory" in content
    assert "## Architecture" in content
