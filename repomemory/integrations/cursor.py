from __future__ import annotations

from pathlib import Path

CURSOR_RULE_FILENAME = "repomemory.mdc"
CURSOR_RULE_CONTENT = """---
description: RepoMemory architectural context for this repository (any stack)
alwaysApply: true
---

# RepoMemory

Before making architectural or cross-cutting changes, read the project memory in `.memory/`:

- `project.md` — ranked insights, architecture, patterns, contradictions, drift
- `codebase.md` — structure for **any** project (React, Go, Python, Laravel, …)
- `domains.md` — modules/domains (Laravel domains or generic module map)
- `graph.md` — Mermaid architecture overview
- `contradictions.md` — memory vs codebase mismatches (if any)
- `laravel.md` — **only if** this is a Laravel/PHP monolith project
- `insights.md` — LLM summary (when generated with `repomemory scan --llm`)
- `history.md` — recent git activity (when available)
- `timeline.jsonl` — scan history over time
- `meta.json` — machine-readable metadata

RepoMemory works with Laravel, React, Next.js, Vue, Django, Go, Rust, and more.
Regenerate after large refactors:

```bash
repomemory scan
```

Prefer conventions documented in project memory over generic framework tutorials.
"""


class CursorIntegration:
    def __init__(self, repo_root: Path) -> None:
        self.repo_root = repo_root
        self.rules_dir = repo_root / ".cursor" / "rules"

    def install(self) -> Path:
        self.rules_dir.mkdir(parents=True, exist_ok=True)
        rule_path = self.rules_dir / CURSOR_RULE_FILENAME
        rule_path.write_text(CURSOR_RULE_CONTENT, encoding="utf-8")
        return rule_path

    def is_installed(self) -> bool:
        return (self.rules_dir / CURSOR_RULE_FILENAME).exists()
