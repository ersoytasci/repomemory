from __future__ import annotations

import json
from pathlib import Path

from repomemory.core.project import ScanResult
from repomemory.detectors.base import Detector


def _read_json(path: Path) -> dict | None:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return None


def _path_exists(root: Path, *parts: str) -> bool:
    return (root.joinpath(*parts)).exists()


class FrameworkDetector(Detector):
    name = "framework"

    def detect(self, root: Path, scan: ScanResult) -> list[str]:
        findings: list[str] = []

        if _path_exists(root, "artisan") and _path_exists(root, "app"):
            findings.append("Laravel (PHP)")
            self._detect_laravel_stack(root, findings)

        if _path_exists(root, "manage.py"):
            findings.append("Django (Python)")

        if _path_exists(root, "pyproject.toml") or _path_exists(root, "requirements.txt"):
            if not any("Django" in f for f in findings):
                findings.append("Python project")

        composer = root / "composer.json"
        if composer.exists() and not any("Laravel" in f for f in findings):
            data = _read_json(composer)
            if data:
                require = {**data.get("require", {}), **data.get("require-dev", {})}
                if "laravel/framework" in require:
                    findings.append("Laravel (PHP)")
                    self._detect_laravel_stack(root, findings)
                elif "symfony/framework-bundle" in require:
                    findings.append("Symfony (PHP)")

        pkg = root / "package.json"
        if pkg.exists():
            data = _read_json(pkg) or {}
            deps = {
                **data.get("dependencies", {}),
                **data.get("devDependencies", {}),
            }
            if "next" in deps:
                findings.append("Next.js")
            if "react" in deps or "react-dom" in deps:
                findings.append("React")
            if "vue" in deps:
                findings.append("Vue")
            if "nuxt" in deps:
                findings.append("Nuxt")
            if "svelte" in deps or "@sveltejs/kit" in deps:
                findings.append("Svelte")
            if "express" in deps:
                findings.append("Express (Node)")
            if "vite" in deps and "Next.js" not in findings:
                findings.append("Vite")
            if "tailwindcss" in deps:
                findings.append("Tailwind CSS")
            if "zustand" in deps:
                findings.append("Zustand (state)")
            if "redux" in deps or "@reduxjs/toolkit" in deps:
                findings.append("Redux (state)")

        if _path_exists(root, "go.mod"):
            findings.append("Go module")
        if _path_exists(root, "Cargo.toml"):
            findings.append("Rust (Cargo)")
        if _path_exists(root, "Gemfile"):
            findings.append("Ruby (Bundler)")

        if _path_exists(root, "docker-compose.yml") or _path_exists(root, "docker-compose.yaml"):
            findings.append("Docker Compose")

        return list(dict.fromkeys(findings))

    def _detect_laravel_stack(self, root: Path, findings: list[str]) -> None:
        composer = _read_json(root / "composer.json") or {}
        require = {**composer.get("require", {}), **composer.get("require-dev", {})}

        if "livewire/livewire" in require:
            findings.append("Livewire")
        if "filament/filament" in require or any(k.startswith("filament/") for k in require):
            findings.append("Filament")
        if "laravel/horizon" in require:
            findings.append("Laravel Horizon (queues)")
        if "predis/predis" in require or "ext-redis" in str(require):
            findings.append("Redis (likely cache/queue)")
        if "laravel/sanctum" in require or "laravel/passport" in require:
            findings.append("API authentication package present")


class PatternDetector(Detector):
    name = "pattern"

    def detect(self, root: Path, scan: ScanResult) -> list[str]:
        findings: list[str] = []
        is_laravel = _path_exists(root, "artisan") or _path_exists(root, "app", "Http")

        if is_laravel:
            self._detect_laravel_patterns(root, findings)

        self._detect_frontend_patterns(root, findings)
        self._detect_python_patterns(root, findings)
        self._detect_go_patterns(root, findings)

        if _path_exists(root, "src", "components") or _path_exists(root, "components"):
            findings.append("Component-based frontend structure")
        if _path_exists(root, "app", "services") or _path_exists(root, "app", "Services"):
            findings.append("Service layer directory present")
        if _path_exists(root, "app", "Repositories") or _path_exists(root, "app", "repositories"):
            findings.append("Repository pattern directories present")
        if _path_exists(root, "app", "Http", "Requests"):
            findings.append("FormRequest validation directory present")
        if _path_exists(root, "app", "Events") or _path_exists(root, "app", "Listeners"):
            findings.append("Event-driven architecture directories present")
        if _path_exists(root, "app", "Jobs") or _path_exists(root, "app", "jobs"):
            findings.append("Queue jobs directory present")
        if _path_exists(root, "routes", "api.php") or _path_exists(root, "routes", "api"):
            findings.append("Dedicated API routes")
        if _path_exists(root, "database", "migrations"):
            findings.append("Database migrations present")

        tests_dir = any(
            _path_exists(root, d)
            for d in ("tests", "test", "spec", "__tests__", "cypress", "playwright")
        )
        if tests_dir:
            findings.append("Automated tests directory present")

        return list(dict.fromkeys(findings))

    def _detect_laravel_patterns(self, root: Path, findings: list[str]) -> None:
        controllers = list((root / "app" / "Http" / "Controllers").glob("*.php"))
        if controllers and len(controllers) <= 30:
            thin_hint = sum(1 for p in controllers if p.stat().st_size < 8000)
            if thin_hint >= max(1, len(controllers) // 2):
                findings.append("Controllers appear relatively thin (heuristic)")

        services = root / "app" / "Services"
        if services.exists() and any(services.rglob("*.php")):
            findings.append("Business logic likely in Services")

        dto_dirs = [root / "app" / "DTO", root / "app" / "Data", root / "app" / "Dtos"]
        if any(d.exists() for d in dto_dirs):
            findings.append("DTO / Data transfer objects directory present")

        repos = root / "app" / "Repositories"
        if repos.exists() and any(repos.rglob("*.php")):
            findings.append("Repository pattern in use")
        elif services.exists():
            findings.append("Repository pattern not prominent (services preferred)")

    def _detect_frontend_patterns(self, root: Path, findings: list[str]) -> None:
        if _path_exists(root, "src", "app") or _path_exists(root, "app"):
            findings.append("App router / pages directory present (Next.js or similar)")
        if _path_exists(root, "src", "hooks") or _path_exists(root, "hooks"):
            findings.append("Custom React hooks directory present")
        if _path_exists(root, "src", "store") or _path_exists(root, "stores"):
            findings.append("State store directory present")
        if _path_exists(root, "public", "api") or _path_exists(root, "pages", "api"):
            findings.append("API routes directory present (Next.js API routes)")

    def _detect_python_patterns(self, root: Path, findings: list[str]) -> None:
        if _path_exists(root, "manage.py") and _path_exists(root, "apps"):
            findings.append("Django apps package layout")
        if _path_exists(root, "alembic") or _path_exists(root, "migrations"):
            findings.append("Database migrations tooling present")

    def _detect_go_patterns(self, root: Path, findings: list[str]) -> None:
        if _path_exists(root, "internal"):
            findings.append("Go internal packages layout")
        if _path_exists(root, "cmd"):
            findings.append("Go cmd entrypoints layout")
