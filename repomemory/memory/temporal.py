from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

from repomemory.core.project import ProjectAnalysis


def append_timeline_event(output_dir: Path, analysis: ProjectAnalysis) -> Path:
    output_dir.mkdir(parents=True, exist_ok=True)
    timeline = output_dir / "timeline.jsonl"

    event = {
        "at": datetime.now(timezone.utc).isoformat(),
        "frameworks": analysis.frameworks,
        "patterns_count": len(analysis.patterns),
        "files": analysis.scan.total_files,
        "contradictions": len(analysis.contradictions) if analysis.contradictions else 0,
        "domains": len(analysis.domain_map.domains) if analysis.domain_map else 0,
    }
    if analysis.scan_diff:
        event["drift"] = analysis.scan_diff.changes[:3]

    with timeline.open("a", encoding="utf-8") as f:
        f.write(json.dumps(event, ensure_ascii=False) + "\n")

    return timeline
