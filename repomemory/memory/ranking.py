from __future__ import annotations

from repomemory.core.intelligence import Contradiction, DomainMap, RankedInsight
from repomemory.core.project import ProjectAnalysis


def build_ranked_insights(
    analysis: ProjectAnalysis,
    *,
    domain_map: DomainMap | None = None,
    contradictions: list[Contradiction] | None = None,
    codebase=None,
) -> list[RankedInsight]:
    insights: list[RankedInsight] = []
    severity_score = {"high": 95, "medium": 75, "low": 55}

    for c in contradictions or []:
        insights.append(
            RankedInsight(
                score=severity_score.get(c.severity, 60),
                category="contradiction",
                text=f"[{c.severity}] {c.claim} — {c.evidence}",
            )
        )

    if domain_map and domain_map.available:
        for domain in domain_map.domains[:6]:
            parts = []
            if domain.controllers:
                parts.append(f"{len(domain.controllers)} controllers")
            if domain.models:
                parts.append(f"{len(domain.models)} models")
            if parts:
                insights.append(
                    RankedInsight(
                        score=70,
                        category="domain",
                        text=f"{domain.name}: {', '.join(parts)}",
                    )
                )

    if codebase and getattr(codebase, "available", False) and codebase.refactor_priority:
        for item in codebase.refactor_priority[:3]:
            insights.append(RankedInsight(score=72, category="structure", text=item))

    for note in (analysis.architecture_notes or [])[:4]:
        insights.append(RankedInsight(score=65, category="architecture", text=note))

    for pattern in (analysis.patterns or [])[:6]:
        insights.append(RankedInsight(score=50, category="pattern", text=pattern))

    insights.sort(key=lambda i: -i.score)
    return insights[:15]
