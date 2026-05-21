from pathlib import Path

from repomemory.core.enrich import enrich_analysis
from repomemory.core.scanner import RepositoryScanner
from repomemory.detectors.engine import DetectionEngine
from repomemory.detectors.stack import primary_stack
from repomemory.memory.writer import MemoryWriter


def test_repomemory_repo_is_generic_stack() -> None:
    root = Path(__file__).resolve().parents[1]
    scan = RepositoryScanner(root).scan()
    analysis = DetectionEngine().analyze(root, scan)
    enrich_analysis(root, analysis, use_llm=False)

    assert primary_stack(analysis.frameworks) in ("python", "generic")
    assert analysis.codebase and analysis.codebase.available
    assert analysis.domain_map and analysis.domain_map.available
    assert analysis.laravel is None


def test_laravel_gets_laravel_analyzer(tmp_path: Path) -> None:
    laravel = Path(__file__).resolve().parents[2] / "yediemin_otopark_test"
    if not laravel.exists():
        return

    scan = RepositoryScanner(laravel).scan()
    analysis = DetectionEngine().analyze(laravel, scan)
    enrich_analysis(laravel, analysis, use_llm=False)

    assert primary_stack(analysis.frameworks) == "laravel"
    assert analysis.laravel and analysis.laravel.available
    assert analysis.domain_map and analysis.domain_map.stack == "laravel"

    out = tmp_path / ".memory"
    MemoryWriter(output_dir=out).write(analysis)
    assert (out / "codebase.md").exists()
    assert (out / "laravel.md").exists()
    assert (out / "domains.md").read_text(encoding="utf-8").startswith("# Domain Map")
