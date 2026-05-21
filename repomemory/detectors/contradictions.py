from __future__ import annotations

from pathlib import Path

from repomemory.core.intelligence import Contradiction, DomainMap
from repomemory.core.project import ProjectAnalysis
from repomemory.detectors.stack import primary_stack


class ContradictionDetector:
    def detect(self, root: Path, analysis: ProjectAnalysis, domain_map: DomainMap | None) -> list[Contradiction]:
        findings: list[Contradiction] = []
        stack = primary_stack(analysis.frameworks)

        if stack == "laravel":
            findings.extend(self._laravel_contradictions(root, analysis, domain_map))
        else:
            findings.extend(self._generic_contradictions(analysis))

        return findings

    def _laravel_contradictions(
        self,
        root: Path,
        analysis: ProjectAnalysis,
        domain_map: DomainMap | None,
    ) -> list[Contradiction]:
        findings: list[Contradiction] = []
        patterns = analysis.patterns

        if any("thin" in p.lower() for p in patterns):
            large = self._large_controllers(root)
            if large:
                findings.append(
                    Contradiction(
                        severity="high",
                        claim="Memory claims thin controllers",
                        evidence=f"Large controllers detected: {', '.join(large[:4])}",
                        recommendation="Extract logic to app/Services; avoid growing fat controllers.",
                    )
                )

        if any("Business logic likely in Services" in p for p in patterns):
            service_count = len(domain_map.services) if domain_map and domain_map.available else 0
            ctrl_count = len(domain_map.controllers) if domain_map and domain_map.available else 0
            if service_count <= 3 and ctrl_count >= 8:
                findings.append(
                    Contradiction(
                        severity="medium",
                        claim="Memory emphasizes Service layer for business logic",
                        evidence=f"Only {service_count} service(s) vs {ctrl_count} controllers",
                        recommendation="Prefer new features in app/Services; refactor hot controllers first.",
                    )
                )

        if any("Repository pattern not prominent" in p for p in patterns):
            repo_dir = root / "app" / "Repositories"
            if repo_dir.exists():
                count = len(list(repo_dir.rglob("*.php")))
                if count >= 3:
                    findings.append(
                        Contradiction(
                            severity="low",
                            claim="Memory says repository pattern is not prominent",
                            evidence=f"app/Repositories contains {count} PHP files",
                            recommendation="Clarify team convention: repositories vs Eloquent in services.",
                        )
                    )

        if any("Event-driven" in p for p in patterns):
            if not (root / "app" / "Events").exists() and not (root / "app" / "Listeners").exists():
                findings.append(
                    Contradiction(
                        severity="low",
                        claim="Event-driven architecture listed in patterns",
                        evidence="app/Events or app/Listeners not found on disk",
                        recommendation="Remove stale pattern or add events if async flows are planned.",
                    )
                )

        return findings

    def _generic_contradictions(self, analysis: ProjectAnalysis) -> list[Contradiction]:
        findings: list[Contradiction] = []
        codebase = analysis.codebase
        if not codebase or not codebase.available:
            return findings

        if any("Component-based" in p for p in analysis.patterns):
            has_components = any("component" in m.name.lower() for m in codebase.modules)
            if not has_components:
                findings.append(
                    Contradiction(
                        severity="low",
                        claim="Component-based frontend structure detected",
                        evidence="No src/components or similar module found in structure scan",
                        recommendation="Verify pattern or document actual UI folder layout.",
                    )
                )

        for big in codebase.large_files[:3]:
            if (big.size_kb or 0) >= 20:
                findings.append(
                    Contradiction(
                        severity="medium",
                        claim="Very large source file may be a god object",
                        evidence=f"`{big.path}` is {big.size_kb}KB",
                        recommendation="Split into smaller modules before adding features.",
                    )
                )
                break

        return findings

    def _large_controllers(self, root: Path, *, min_bytes: int = 12_000) -> list[str]:
        ctrl_dir = root / "app" / "Http" / "Controllers"
        if not ctrl_dir.exists():
            return []
        large: list[str] = []
        for path in ctrl_dir.rglob("*.php"):
            if path.name == "Controller.php":
                continue
            try:
                if path.stat().st_size >= min_bytes:
                    large.append(f"{path.name} ({path.stat().st_size // 1024}KB)")
            except OSError:
                continue
        return sorted(large, key=lambda x: -int(x.split("(")[1].rstrip("KB)")) if "(" in x else 0)
