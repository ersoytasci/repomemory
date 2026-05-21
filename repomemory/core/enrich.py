from __future__ import annotations

from pathlib import Path

from repomemory.core.project import ProjectAnalysis
from repomemory.detectors.contradictions import ContradictionDetector
from repomemory.detectors.generic_modules import GenericModuleMapper
from repomemory.detectors.generic_structure import GenericStructureAnalyzer
from repomemory.detectors.laravel_controllers import LaravelControllerAnalyzer
from repomemory.detectors.laravel_deep import LaravelDeepDetector
from repomemory.detectors.stack import primary_stack
from repomemory.memory.ranking import build_ranked_insights
from repomemory.providers.llm import LlmSummarizer


def enrich_analysis(
    root: Path,
    analysis: ProjectAnalysis,
    *,
    use_llm: bool = False,
    llm_model: str | None = None,
) -> ProjectAnalysis:
    stack = primary_stack(analysis.frameworks)
    analysis.codebase = GenericStructureAnalyzer().analyze(root, analysis.frameworks)

    if stack == "laravel":
        analysis.domain_map = LaravelDeepDetector().map_domains(root)
        analysis.laravel = LaravelControllerAnalyzer().analyze(root)
    else:
        analysis.domain_map = GenericModuleMapper().map(root, analysis.frameworks)
        analysis.laravel = None

    analysis.contradictions = ContradictionDetector().detect(root, analysis, analysis.domain_map)
    analysis.ranked_insights = build_ranked_insights(
        analysis,
        domain_map=analysis.domain_map,
        contradictions=analysis.contradictions,
        codebase=analysis.codebase,
    )

    if use_llm:
        analysis.llm = LlmSummarizer(model=llm_model).summarize(analysis)

    return analysis
