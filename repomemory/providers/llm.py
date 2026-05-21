from __future__ import annotations

import os

from repomemory.core.intelligence import LlmInsights
from repomemory.core.project import ProjectAnalysis


class LlmSummarizer:
    def __init__(self, model: str | None = None) -> None:
        self.model = model or os.environ.get("REPOMEMORY_MODEL", "gpt-4o-mini")

    def summarize(self, analysis: ProjectAnalysis) -> LlmInsights:
        try:
            import litellm
        except ImportError:
            return LlmInsights(
                available=False,
                error="litellm not installed. Run: pip install repomemory[llm]",
            )

        if not self._has_api_key():
            return LlmInsights(
                available=False,
                error="No API key found. Set OPENAI_API_KEY, ANTHROPIC_API_KEY, or LITELLM_API_KEY.",
            )

        prompt = self._build_prompt(analysis)
        try:
            response = litellm.completion(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": (
                            "You are a senior software architect. Summarize the repository "
                            "for an AI coding assistant. Be concise, factual, use bullet points. "
                            "Mention domains, risks, and where to put new code. Max 400 words."
                        ),
                    },
                    {"role": "user", "content": prompt},
                ],
                temperature=0.2,
                max_tokens=800,
            )
            text = response.choices[0].message.content or ""
            return LlmInsights(available=True, model=self.model, summary=text.strip())
        except Exception as exc:  # noqa: BLE001 — surface provider errors to CLI
            return LlmInsights(available=False, model=self.model, error=str(exc))

    def _has_api_key(self) -> bool:
        keys = (
            "OPENAI_API_KEY",
            "ANTHROPIC_API_KEY",
            "AZURE_API_KEY",
            "GEMINI_API_KEY",
            "LITELLM_API_KEY",
        )
        return any(os.environ.get(k) for k in keys)

    def _build_prompt(self, analysis: ProjectAnalysis) -> str:
        lines = [
            f"Root: {analysis.root}",
            f"Frameworks: {', '.join(analysis.frameworks)}",
            f"Patterns: {'; '.join(analysis.patterns)}",
            f"Architecture: {'; '.join(analysis.architecture_notes)}",
            f"Conventions: {'; '.join(analysis.conventions)}",
        ]
        if analysis.domain_map and analysis.domain_map.available:
            lines.append(f"Services: {', '.join(analysis.domain_map.services)}")
            for d in analysis.domain_map.domains[:8]:
                lines.append(
                    f"Domain {d.name}: controllers={d.controllers[:6]}, models={d.models[:6]}"
                )
        if analysis.contradictions:
            lines.append("Contradictions:")
            for c in analysis.contradictions:
                lines.append(f"  - [{c.severity}] {c.claim} | {c.evidence}")
        if analysis.git and analysis.git.available:
            lines.append(f"Git branch: {analysis.git.branch}")
            lines.append(f"Recent commits: {'; '.join(analysis.git.recent_commits[:5])}")
        return "\n".join(lines)
