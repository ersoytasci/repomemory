from pathlib import Path

from repomemory.core.enrich import enrich_analysis
from repomemory.core.scanner import RepositoryScanner
from repomemory.detectors.engine import DetectionEngine
from repomemory.memory.writer import MemoryWriter


def test_phase3_enrich_repomemory_repo(tmp_path: Path) -> None:
    root = Path(__file__).resolve().parents[1]
    scan = RepositoryScanner(root).scan()
    analysis = DetectionEngine().analyze(root, scan)
    enrich_analysis(root, analysis, use_llm=False)

    assert analysis.domain_map is None or not analysis.domain_map.available

    out = tmp_path / ".memory"
    MemoryWriter(output_dir=out).write(analysis)
    assert (out / "timeline.jsonl").exists()


def test_phase3_laravel_domains(tmp_path: Path) -> None:
    laravel_root = Path(__file__).resolve().parents[2] / "yediemin_otopark_test"
    if not laravel_root.exists():
        return

    scan = RepositoryScanner(laravel_root).scan()
    analysis = DetectionEngine().analyze(laravel_root, scan)
    enrich_analysis(laravel_root, analysis, use_llm=False)

    assert analysis.domain_map is not None
    assert analysis.domain_map.available
    assert len(analysis.domain_map.controllers) >= 5
    assert any(d.name == "Vehicles" for d in analysis.domain_map.domains)

    out = tmp_path / ".memory"
    MemoryWriter(output_dir=out).write(analysis)
    assert (out / "domains.md").exists()
    assert (out / "graph.md").exists()
    content = (out / "project.md").read_text(encoding="utf-8")
    assert "Top Insights" in content
