from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

from repomemory.core.git import GitHistory
from repomemory.core.intelligence import (
    CodebaseStructure,
    Contradiction,
    DomainMap,
    LaravelArchitecture,
    LlmInsights,
    RankedInsight,
)


@dataclass
class ScanDiff:
    """Changes compared to the previous scan."""

    has_previous: bool = False
    changes: list[str] = field(default_factory=list)


@dataclass
class ScanResult:
    """Raw filesystem scan output."""

    root: Path
    total_files: int = 0
    total_dirs: int = 0
    extensions: dict[str, int] = field(default_factory=dict)
    top_level_dirs: list[str] = field(default_factory=list)
    top_level_files: list[str] = field(default_factory=list)
    manifest_files: list[str] = field(default_factory=list)
    sample_paths: list[str] = field(default_factory=list)


@dataclass
class ProjectAnalysis:
    """Enriched analysis after detectors run."""

    root: Path
    scan: ScanResult
    frameworks: list[str] = field(default_factory=list)
    patterns: list[str] = field(default_factory=list)
    conventions: list[str] = field(default_factory=list)
    architecture_notes: list[str] = field(default_factory=list)
    important_notes: list[str] = field(default_factory=list)
    structure_summary: list[str] = field(default_factory=list)
    git: GitHistory | None = None
    scan_diff: ScanDiff | None = None
    domain_map: DomainMap | None = None
    contradictions: list[Contradiction] = field(default_factory=list)
    ranked_insights: list[RankedInsight] = field(default_factory=list)
    llm: LlmInsights | None = None
    laravel: LaravelArchitecture | None = None
    codebase: CodebaseStructure | None = None
