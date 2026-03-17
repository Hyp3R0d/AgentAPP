from __future__ import annotations

from pathlib import Path


class FileLoader:
    SUPPORTED_SUFFIXES = {".txt", ".md"}

    def load(self, path: str) -> list[tuple[str, str]]:
        target = Path(path)
        if not target.exists():
            raise FileNotFoundError(path)

        files: list[Path]
        if target.is_file():
            files = [target]
        else:
            files = [p for p in target.rglob("*") if p.is_file() and p.suffix.lower() in self.SUPPORTED_SUFFIXES]

        out: list[tuple[str, str]] = []
        for f in files:
            content = f.read_text(encoding="utf-8", errors="ignore")
            out.append((str(f), content))
        return out
