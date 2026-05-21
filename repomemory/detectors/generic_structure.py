from __future__ import annotations

from pathlib import Path

from repomemory.core.intelligence import CodebaseStructure, ModuleEntry
from repomemory.detectors.stack import primary_stack

SOURCE_EXTENSIONS = {
    ".py",
    ".php",
    ".js",
    ".jsx",
    ".ts",
    ".tsx",
    ".vue",
    ".go",
    ".rs",
    ".rb",
    ".java",
    ".kt",
    ".cs",
    ".swift",
}

ENTRY_POINT_NAMES = {
    "main.py",
    "app.py",
    "manage.py",
    "main.go",
    "index.js",
    "index.ts",
    "main.ts",
    "server.js",
    "server.ts",
    "App.tsx",
    "App.jsx",
    "main.rs",
    "Program.cs",
}

MODULE_ROOTS = [
    "src",
    "lib",
    "app",
    "apps",
    "packages",
    "internal",
    "pkg",
    "cmd",
    "server",
    "client",
    "api",
    "services",
    "components",
    "pages",
    "features",
    "modules",
    "backend",
    "frontend",
]


class GenericStructureAnalyzer:
    def analyze(self, root: Path, frameworks: list[str]) -> CodebaseStructure:
        stack = primary_stack(frameworks)
        modules = self._discover_modules(root)
        large_files = self._large_source_files(root)
        entry_points = self._entry_points(root)
        notes = [
            f"Primary stack: {stack}",
            f"Modules/areas discovered: {len(modules)}",
        ]
        if large_files:
            notes.append(f"Largest source file: {large_files[0].path} ({large_files[0].size_kb}KB)")

        return CodebaseStructure(
            available=True,
            stack=stack,
            modules=modules,
            large_files=large_files[:15],
            entry_points=entry_points,
            refactor_priority=[
                f"{f.path} ({f.size_kb}KB) — consider splitting"
                for f in large_files
                if f.size_kb >= 12
            ][:10],
            notes=notes,
        )

    def _discover_modules(self, root: Path) -> list[ModuleEntry]:
        modules: list[ModuleEntry] = []
        seen: set[str] = set()

        for mod_root_name in MODULE_ROOTS:
            mod_root = root / mod_root_name
            if not mod_root.is_dir():
                continue
            for child in sorted(mod_root.iterdir()):
                if not child.is_dir() or child.name.startswith("."):
                    continue
                key = f"{mod_root_name}/{child.name}"
                if key in seen:
                    continue
                seen.add(key)
                files = list(child.rglob("*"))
                file_count = sum(1 for f in files if f.is_file() and f.suffix in SOURCE_EXTENSIONS)
                if file_count == 0:
                    continue
                sample = [
                    str(f.relative_to(root)).replace("\\", "/")
                    for f in files
                    if f.is_file() and f.suffix in SOURCE_EXTENSIONS
                ][:6]
                modules.append(
                    ModuleEntry(
                        name=key,
                        path=key,
                        file_count=file_count,
                        sample_files=sample,
                    )
                )

        if not modules:
            for child in sorted(root.iterdir()):
                if child.is_dir() and not child.name.startswith("."):
                    fc = sum(
                        1
                        for f in child.rglob("*")
                        if f.is_file() and f.suffix in SOURCE_EXTENSIONS
                    )
                    if fc >= 3:
                        modules.append(
                            ModuleEntry(
                                name=child.name,
                                path=child.name,
                                file_count=fc,
                                sample_files=[],
                            )
                        )
        return modules[:25]

    def _large_source_files(self, root: Path) -> list[ModuleEntry]:
        large: list[ModuleEntry] = []
        ignore = {
            "node_modules",
            "vendor",
            ".git",
            "dist",
            "build",
            "storage",
            "public/build",
        }
        for path in root.rglob("*"):
            if not path.is_file() or path.suffix not in SOURCE_EXTENSIONS:
                continue
            if any(part in ignore for part in path.parts):
                continue
            try:
                size = path.stat().st_size
            except OSError:
                continue
            if size >= 6 * 1024:
                large.append(
                    ModuleEntry(
                        name=path.name,
                        path=str(path.relative_to(root)).replace("\\", "/"),
                        file_count=1,
                        sample_files=[],
                        size_kb=size // 1024,
                    )
                )
        large.sort(key=lambda e: -(e.size_kb or 0))
        return large

    def _entry_points(self, root: Path) -> list[str]:
        found: list[str] = []
        for name in ENTRY_POINT_NAMES:
            for path in root.rglob(name):
                if path.is_file() and "node_modules" not in path.parts and "vendor" not in path.parts:
                    found.append(str(path.relative_to(root)).replace("\\", "/"))
        return list(dict.fromkeys(found))[:12]
