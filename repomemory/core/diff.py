from __future__ import annotations

import json
from pathlib import Path

from repomemory.core.project import ProjectAnalysis, ScanDiff


def load_previous_meta(meta_path: Path) -> dict | None:
    if not meta_path.exists():
        return None
    try:
        return json.loads(meta_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return None


def diff_against_previous(analysis: ProjectAnalysis, meta_path: Path) -> ScanDiff:
    previous = load_previous_meta(meta_path)
    if not previous:
        return ScanDiff(has_previous=False, changes=["First scan — no previous memory to compare."])

    changes: list[str] = []
    prev_fw = set(previous.get("frameworks", []))
    curr_fw = set(analysis.frameworks)
    added_fw = sorted(curr_fw - prev_fw)
    removed_fw = sorted(prev_fw - curr_fw)
    if added_fw:
        changes.append(f"Frameworks added: {', '.join(added_fw)}")
    if removed_fw:
        changes.append(f"Frameworks removed: {', '.join(removed_fw)}")

    prev_pat = set(previous.get("patterns", []))
    curr_pat = set(analysis.patterns)
    added_pat = sorted(curr_pat - prev_pat)
    removed_pat = sorted(prev_pat - curr_pat)
    if added_pat:
        suffix = " …" if len(added_pat) > 5 else ""
        changes.append(f"Patterns added: {', '.join(added_pat[:5])}{suffix}")
    if removed_pat:
        suffix = " …" if len(removed_pat) > 5 else ""
        changes.append(f"Patterns removed: {', '.join(removed_pat[:5])}{suffix}")

    prev_files = previous.get("stats", {}).get("files")
    curr_files = analysis.scan.total_files
    if prev_files is not None and prev_files != curr_files:
        delta = curr_files - prev_files
        sign = "+" if delta >= 0 else ""
        changes.append(f"Indexed file count: {prev_files} → {curr_files} ({sign}{delta})")

    prev_at = previous.get("generated_at", "unknown")
    changes.insert(0, f"Previous scan: {prev_at}")

    if len(changes) <= 1:
        changes.append("No significant detector changes since last scan.")

    return ScanDiff(has_previous=True, changes=changes)
