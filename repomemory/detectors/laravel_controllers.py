from __future__ import annotations

import re
from pathlib import Path

from repomemory.core.intelligence import ControllerProfile, LaravelArchitecture


class LaravelControllerAnalyzer:
    def analyze(self, root: Path) -> LaravelArchitecture:
        if not (root / "artisan").exists():
            return LaravelArchitecture(available=False)

        ctrl_dir = root / "app" / "Http" / "Controllers"
        profiles: list[ControllerProfile] = []
        for path in sorted(ctrl_dir.rglob("*.php")):
            if path.name == "Controller.php":
                continue
            try:
                text = path.read_text(encoding="utf-8", errors="ignore")
                size = path.stat().st_size
            except OSError:
                continue
            public_methods = len(
                re.findall(r"^\s*public\s+function\s+(\w+)", text, re.MULTILINE)
            )
            size_kb = size // 1024
            suggestion = "keep thin"
            if size_kb >= 12:
                suggestion = "extract to app/Services — high priority"
            elif size_kb >= 6:
                suggestion = "consider extracting heavy actions to Services"

            rel = path.relative_to(root)
            profiles.append(
                ControllerProfile(
                    name=path.stem,
                    path=str(rel).replace("\\", "/"),
                    size_kb=size_kb,
                    public_methods=public_methods,
                    suggestion=suggestion,
                )
            )

        profiles.sort(key=lambda p: -p.size_kb)
        route_hints = self._route_controller_hints(root)
        refactor = [
            f"{p.name} ({p.size_kb}KB, {p.public_methods} methods) → {p.suggestion}"
            for p in profiles
            if p.size_kb >= 6
        ][:8]

        return LaravelArchitecture(
            available=True,
            controllers=profiles,
            route_hints=route_hints,
            refactor_priority=refactor,
        )

    def _route_controller_hints(self, root: Path) -> list[str]:
        hints: list[str] = []
        web = root / "routes" / "web.php"
        if not web.exists():
            return hints
        try:
            text = web.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            return hints
        groups = re.findall(
            r"Route::prefix\(['\"]([^'\"]+)['\"]\).*?name\(['\"]([^'\"]+)['\"]\)",
            text,
            re.DOTALL,
        )
        for prefix, name in groups[:10]:
            hints.append(f"`{prefix}` → route name `{name}.*`")
        for ctrl in re.findall(r"\[(\w+Controller)::class", text):
            if ctrl not in [h for h in hints]:
                pass
        # Simpler: prefix groups from web.php
        for m in re.finditer(r"prefix\(['\"](\w+)['\"]\)", text):
            p = m.group(1)
            if f"prefix `{p}`" not in hints:
                hints.append(f"Route group: `{p}`")
        return hints[:15]
