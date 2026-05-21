from __future__ import annotations

from pathlib import Path

from repomemory.core.project import ProjectAnalysis, ScanResult
from repomemory.detectors.framework import FrameworkDetector, PatternDetector


class DetectionEngine:
    def __init__(self) -> None:
        self.detectors = [
            FrameworkDetector(),
            PatternDetector(),
        ]

    def analyze(self, root: Path, scan: ScanResult) -> ProjectAnalysis:
        frameworks: list[str] = []
        patterns: list[str] = []

        for detector in self.detectors:
            findings = detector.detect(root, scan)
            if detector.name == "framework":
                frameworks.extend(findings)
            else:
                patterns.extend(findings)

        analysis = ProjectAnalysis(
            root=root,
            scan=scan,
            frameworks=list(dict.fromkeys(frameworks)),
            patterns=list(dict.fromkeys(patterns)),
        )
        analysis.structure_summary = self._structure_summary(scan)
        analysis.architecture_notes = self._architecture_notes(analysis)
        analysis.conventions = self._conventions(analysis)
        analysis.important_notes = self._important_notes(analysis)
        return analysis

    def _structure_summary(self, scan: ScanResult) -> list[str]:
        lines: list[str] = []
        if scan.top_level_dirs:
            lines.append(f"Top-level directories: {', '.join(scan.top_level_dirs[:20])}")
        if scan.manifest_files:
            lines.append(f"Manifest / config files: {', '.join(scan.manifest_files)}")
        lines.append(f"Indexed files: {scan.total_files:,} across {scan.total_dirs:,} directories")
        if scan.extensions:
            top_ext = sorted(scan.extensions.items(), key=lambda x: -x[1])[:8]
            ext_str = ", ".join(f"{ext} ({count})" for ext, count in top_ext)
            lines.append(f"Dominant file types: {ext_str}")
        return lines

    def _architecture_notes(self, analysis: ProjectAnalysis) -> list[str]:
        notes: list[str] = []
        fw = analysis.frameworks

        if any("Laravel" in f for f in fw):
            notes.append("PHP monolith with Laravel conventions")
            if any("Service layer" in p for p in analysis.patterns):
                notes.append("Service-oriented application structure")
            if any("Event-driven" in p for p in analysis.patterns):
                notes.append("Event/listener flow present")
            if any("Queue jobs" in p for p in analysis.patterns):
                notes.append("Background work via queue jobs")
            if any("Redis" in f for f in fw):
                notes.append("Redis likely used for cache or queues")

        if any(f in ("React", "Next.js", "Vue", "Nuxt", "Svelte") for f in fw):
            notes.append("Frontend SPA or meta-framework detected")
            if any("Component-based" in p for p in analysis.patterns):
                notes.append("UI organized as reusable components")
            if any("App router" in p for p in analysis.patterns):
                notes.append("File-based routing (app/ or pages/)")

        if any("Django" in f for f in fw):
            notes.append("Django Python web application")
            if any("apps package" in p for p in analysis.patterns):
                notes.append("Multi-app Django layout under apps/")

        if any("Go module" in f for f in fw):
            notes.append("Go project with module layout")
            if any("internal packages" in p for p in analysis.patterns):
                notes.append("Standard Go internal/ package structure")

        if any("Docker Compose" in f for f in fw):
            notes.append("Multi-service deployment via Docker Compose")

        if not notes:
            notes.append("Polyglot or custom layout — review sample paths for domain boundaries")

        return notes

    def _conventions(self, analysis: ProjectAnalysis) -> list[str]:
        conventions: list[str] = []
        patterns = analysis.patterns

        if any("FormRequest" in p for p in patterns):
            conventions.append("HTTP validation likely centralized in FormRequest classes")
        if any("DTO" in p for p in patterns):
            conventions.append("DTOs used for structured data transfer")
        if any("Repository pattern in use" in p for p in patterns):
            conventions.append("Repository pattern used for data access")
        elif any("Repository pattern not prominent" in p for p in patterns):
            conventions.append("Data access may favor services over repositories")
        if any("thin" in p.lower() for p in patterns):
            conventions.append("Thin controllers — push logic to services")
        if any("tests" in p.lower() for p in patterns):
            conventions.append("Test directories present — follow existing test layout")

        if not conventions:
            conventions.append("Run another scan after more code lands to refine conventions")

        return conventions

    def _important_notes(self, analysis: ProjectAnalysis) -> list[str]:
        notes: list[str] = []
        if any("Event-driven" in p for p in analysis.patterns):
            notes.append("Side effects may be wired through domain events")
        if any("Queue jobs" in p for p in analysis.patterns):
            notes.append("Long-running or async work may be deferred to queues")
        if any("API routes" in p for p in analysis.patterns):
            notes.append("HTTP API surface is separated from web routes")
        notes.append(
            "This file is auto-generated by RepoMemory. Re-run `repomemory scan` after major refactors."
        )
        return notes
