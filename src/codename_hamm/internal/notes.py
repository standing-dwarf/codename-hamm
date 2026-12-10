import re
from dataclasses import dataclass
from datetime import datetime, timedelta
from fnmatch import fnmatch
from pathlib import Path

from codename_hamm import config

_TAG_RE = re.compile(r"(?:^|(?<=[\s,]))#([A-Za-z][A-Za-z0-9_-]*)")


def extract_tags(text: str) -> list[str]:
    """Extract unique #tag identifiers from note content."""
    return list(dict.fromkeys(_TAG_RE.findall(text)))


def _format_timestamp(timestamp: float) -> str:
    return datetime.fromtimestamp(timestamp).strftime("%Y-%m-%d %H:%M:%S")


@dataclass(frozen=True)
class Note:
    path: Path

    @property
    def name(self) -> str:
        return self.path.stem

    @property
    def content(self) -> str:
        return self.path.read_text(encoding="utf-8", errors="replace")

    @property
    def preview(self) -> str:
        collapsed = " ".join(self.content.split())
        if len(collapsed) <= 60:
            return collapsed
        return f"{collapsed[:57]}..."

    @property
    def updated_at(self) -> str:
        return _format_timestamp(self.path.stat().st_mtime)

    @property
    def tags(self) -> list[str]:
        return extract_tags(self.content)


def create(tags: list[str] | None = None, *, now: datetime | None = None) -> Note:
    config.PATH.mkdir(parents=True, exist_ok=True)
    path = _unique_path(now or datetime.now())
    if tags:
        content = " ".join(f"#{tag.lstrip('#')}" for tag in tags) + "\n\n"
    else:
        content = ""
    path.write_text(content, encoding="utf-8")
    return Note(path)


def search(query: str = "") -> list[Note]:
    if not config.PATH.exists():
        return []

    paths = sorted(
        config.PATH.glob("*.md"),
        key=lambda p: p.stat().st_mtime,
        reverse=True,
    )
    if not query:
        return [Note(p) for p in paths]

    return [Note(p) for p in paths if _matches(p, query)]


def _unique_path(now: datetime) -> Path:
    candidate_time = now.replace(microsecond=0)
    while True:
        name = candidate_time.strftime("%Y%m%d-%H%M%S-%a")
        candidate = config.PATH / f"{name}.md"
        if not candidate.exists():
            return candidate
        candidate_time += timedelta(seconds=1)


def _matches(path: Path, query: str) -> bool:
    q = query.lower()
    name_pattern = q if any(c in q for c in "*?[") else f"*{q}*"
    if fnmatch(path.stem.lower(), name_pattern) or fnmatch(
        path.name.lower(), name_pattern
    ):
        return True
    content = path.read_text(encoding="utf-8", errors="ignore").lower()
    return fnmatch(content, f"*{q}*")
