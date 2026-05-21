from __future__ import annotations

from abc import ABC, abstractmethod
from pathlib import Path

from repomemory.core.project import ScanResult


class Detector(ABC):
    name: str = "base"

    @abstractmethod
    def detect(self, root: Path, scan: ScanResult) -> list[str]:
        """Return human-readable findings."""
