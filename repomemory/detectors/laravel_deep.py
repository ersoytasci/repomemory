from __future__ import annotations

import re
from pathlib import Path

from repomemory.core.intelligence import DomainBoundary, DomainMap
from repomemory.core.project import ScanResult
from repomemory.detectors.base import Detector

DOMAIN_RULES: list[tuple[str, list[str]]] = [
    ("Vehicles", ["vehicle", "impound", "tow", "plate", "brand", "color"]),
    ("Firms & Branches", ["firm", "branch"]),
    ("Finance", ["finance", "transaction"]),
    ("Support", ["support", "ticket"]),
    ("Users & Auth", ["user", "auth", "login"]),
    ("Settings", ["setting", "definition", "notification", "system"]),
    ("Operations", ["dashboard", "activity", "log", "quick", "contact", "trial"]),
]


class LaravelDeepDetector(Detector):
    name = "laravel_deep"

    def detect(self, root: Path, scan: ScanResult) -> list[str]:
        return []

    def map_domains(self, root: Path) -> DomainMap:
        if not (root / "artisan").exists():
            return DomainMap(available=False)

        services = self._list_php(root / "app" / "Services")
        controllers = self._list_php(root / "app" / "Http" / "Controllers", recursive=True)
        models = self._list_php(root / "app" / "Models")
        route_modules = self._route_modules(root)

        domains = self._build_domains(controllers, models, route_modules)
        notes: list[str] = []
        if services:
            notes.append(f"Services ({len(services)}): {', '.join(services)}")
        if len(controllers) >= 10:
            notes.append(f"Backend-heavy: {len(controllers)} controllers under app/Http/Controllers")
        if route_modules:
            notes.append(f"Route areas: {', '.join(route_modules[:12])}")

        return DomainMap(
            available=True,
            stack="laravel",
            services=services,
            controllers=controllers,
            models=models,
            domains=domains,
            route_modules=route_modules,
            notes=notes,
        )

    def _list_php(self, path: Path, *, recursive: bool = False) -> list[str]:
        if not path.exists():
            return []
        glob = path.rglob("*.php") if recursive else path.glob("*.php")
        names: list[str] = []
        for p in sorted(glob):
            if p.name == "Controller.php" and p.parent.name == "Controllers":
                continue
            rel = p.relative_to(path)
            names.append(str(rel).replace("\\", "/").removesuffix(".php"))
        return names[:40]

    def _route_modules(self, root: Path) -> list[str]:
        modules: list[str] = []
        for route_file in (root / "routes").glob("*.php"):
            try:
                text = route_file.read_text(encoding="utf-8", errors="ignore")
            except OSError:
                continue
            prefixes = re.findall(r"Route::prefix\(['\"]([^'\"]+)['\"]\)", text)
            modules.extend(prefixes)
            if "admin" in text and "admin" not in modules:
                modules.append("admin")
        return list(dict.fromkeys(modules))

    def _build_domains(
        self,
        controllers: list[str],
        models: list[str],
        route_prefixes: list[str],
    ) -> list[DomainBoundary]:
        buckets: dict[str, DomainBoundary] = {
            name: DomainBoundary(name=name) for name, _ in DOMAIN_RULES
        }
        buckets["Other"] = DomainBoundary(name="Other")

        def classify(name: str) -> str:
            lower = name.lower()
            for domain_name, keywords in DOMAIN_RULES:
                if any(k in lower for k in keywords):
                    return domain_name
            return "Other"

        for ctrl in controllers:
            base = Path(ctrl).name
            buckets[classify(base)].controllers.append(base)

        for model in models:
            buckets[classify(model)].models.append(model)

        for prefix in route_prefixes:
            buckets[classify(prefix)].route_prefixes.append(prefix)

        return [
            b
            for b in buckets.values()
            if b.controllers or b.models or b.route_prefixes
        ]
