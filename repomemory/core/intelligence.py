from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class DomainBoundary:
    name: str
    controllers: list[str] = field(default_factory=list)
    models: list[str] = field(default_factory=list)
    route_prefixes: list[str] = field(default_factory=list)


@dataclass
class DomainMap:
    """Structured map of application modules/domains (any stack)."""

    available: bool = False
    stack: str = "generic"
    services: list[str] = field(default_factory=list)
    controllers: list[str] = field(default_factory=list)
    models: list[str] = field(default_factory=list)
    domains: list[DomainBoundary] = field(default_factory=list)
    route_modules: list[str] = field(default_factory=list)
    notes: list[str] = field(default_factory=list)


@dataclass
class ModuleEntry:
    name: str
    path: str
    file_count: int = 0
    sample_files: list[str] = field(default_factory=list)
    size_kb: int = 0


@dataclass
class CodebaseStructure:
    """Universal deep structure analysis (all project types)."""

    available: bool = False
    stack: str = "generic"
    modules: list[ModuleEntry] = field(default_factory=list)
    large_files: list[ModuleEntry] = field(default_factory=list)
    entry_points: list[str] = field(default_factory=list)
    refactor_priority: list[str] = field(default_factory=list)
    notes: list[str] = field(default_factory=list)


@dataclass
class Contradiction:
    severity: str  # low | medium | high
    claim: str
    evidence: str
    recommendation: str


@dataclass
class RankedInsight:
    score: int
    category: str
    text: str


@dataclass
class LlmInsights:
    available: bool = False
    model: str | None = None
    summary: str = ""
    error: str | None = None


@dataclass
class ControllerProfile:
    name: str
    path: str
    size_kb: int
    public_methods: int
    suggestion: str


@dataclass
class LaravelArchitecture:
    available: bool = False
    controllers: list[ControllerProfile] = field(default_factory=list)
    route_hints: list[str] = field(default_factory=list)
    refactor_priority: list[str] = field(default_factory=list)
