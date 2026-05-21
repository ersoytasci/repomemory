from __future__ import annotations

from pathlib import Path

from repomemory.core.intelligence import DomainBoundary, DomainMap
from repomemory.detectors.generic_structure import GenericStructureAnalyzer
from repomemory.detectors.stack import primary_stack


class GenericModuleMapper:
    """Build domain map for non-Laravel (and fallback) projects."""

    def map(self, root: Path, frameworks: list[str]) -> DomainMap:
        structure = GenericStructureAnalyzer().analyze(root, frameworks)
        stack = primary_stack(frameworks)

        domains: list[DomainBoundary] = []
        for mod in structure.modules[:20]:
            domains.append(
                DomainBoundary(
                    name=mod.name,
                    controllers=mod.sample_files[:8],
                    models=[],
                    route_prefixes=[],
                )
            )

        notes = list(structure.notes)
        if structure.entry_points:
            notes.append(f"Entry points: {', '.join(structure.entry_points[:5])}")

        return DomainMap(
            available=bool(domains) or bool(notes),
            services=[],
            controllers=[],
            models=[],
            domains=domains,
            route_modules=structure.entry_points[:10],
            notes=notes,
            stack=stack,
        )
