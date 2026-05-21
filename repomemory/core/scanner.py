from __future__ import annotations

from pathlib import Path

from repomemory.core.project import ScanResult

DEFAULT_IGNORE_DIRS = {
    ".git",
    ".hg",
    ".svn",
    ".memory",
    ".cursor",
    ".idea",
    ".vscode",
    "node_modules",
    "vendor",
    "dist",
    "build",
    "out",
    "target",
    "__pycache__",
    ".pytest_cache",
    ".mypy_cache",
    ".ruff_cache",
    "coverage",
    "htmlcov",
    ".venv",
    "venv",
    "env",
    ".env",
    "storage/logs",
    "storage/framework",
    "bootstrap/cache",
    "public/build",
    "public/hot",
}

DEFAULT_IGNORE_FILES = {
    ".DS_Store",
    "Thumbs.db",
    ".env",
    ".env.local",
    ".env.production",
}

MANIFEST_NAMES = {
    "composer.json",
    "package.json",
    "pyproject.toml",
    "requirements.txt",
    "Pipfile",
    "go.mod",
    "Cargo.toml",
    "Gemfile",
    "pom.xml",
    "build.gradle",
    "build.gradle.kts",
    "docker-compose.yml",
    "docker-compose.yaml",
    "Dockerfile",
    "artisan",
    "manage.py",
    "next.config.js",
    "next.config.mjs",
    "next.config.ts",
    "vite.config.ts",
    "vite.config.js",
    "tailwind.config.js",
    "tailwind.config.ts",
    "phpunit.xml",
    "phpunit.xml.dist",
}


class RepositoryScanner:
    def __init__(
        self,
        root: Path,
        *,
        ignore_dirs: set[str] | None = None,
        ignore_files: set[str] | None = None,
        max_sample_paths: int = 80,
    ) -> None:
        self.root = root.resolve()
        self.ignore_dirs = ignore_dirs or DEFAULT_IGNORE_DIRS
        self.ignore_files = ignore_files or DEFAULT_IGNORE_FILES
        self.max_sample_paths = max_sample_paths

    def scan(self) -> ScanResult:
        if not self.root.is_dir():
            raise NotADirectoryError(f"Not a directory: {self.root}")

        result = ScanResult(root=self.root)
        sample: list[str] = []

        for path in sorted(self.root.iterdir()):
            name = path.name
            if path.is_dir():
                if name in self.ignore_dirs:
                    continue
                result.top_level_dirs.append(name)
            elif path.is_file():
                result.top_level_files.append(name)
                if name in MANIFEST_NAMES:
                    result.manifest_files.append(name)

        for current, dirnames, filenames in self._walk():
            rel = current.relative_to(self.root)
            depth = 0 if rel == Path(".") else len(rel.parts)

            dirnames[:] = sorted(
                d for d in dirnames if d not in self.ignore_dirs and not self._ignored_path(rel / d)
            )

            for dirname in dirnames:
                result.total_dirs += 1

            for filename in sorted(filenames):
                if filename in self.ignore_files:
                    continue
                file_path = current / filename
                if self._ignored_path(file_path.relative_to(self.root)):
                    continue

                result.total_files += 1
                ext = file_path.suffix.lower() or "(no extension)"
                result.extensions[ext] = result.extensions.get(ext, 0) + 1

                rel_file = file_path.relative_to(self.root)
                if filename in MANIFEST_NAMES and filename not in result.manifest_files:
                    result.manifest_files.append(str(rel_file))

                if depth <= 3 and len(sample) < self.max_sample_paths:
                    sample.append(str(rel_file))

        result.sample_paths = sample
        return result

    def _walk(self):
        yield from self.root.walk(top_down=True, follow_symlinks=False)

    def _ignored_path(self, rel: Path) -> bool:
        parts = rel.parts
        return any(part in self.ignore_dirs for part in parts)
