"""Helpers shared by the content builders in tools/."""
from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any, Iterable

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")


def load_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def check_increasing(values: list[int], label: str) -> list[str]:
    """Strictly increasing: a repeated page is a transcription error too."""
    ok = all(a < b for a, b in zip(values, values[1:]))
    return [] if ok else [f"{label} not strictly increasing: {values}"]


def display_path(path: Path) -> str:
    """Repo-relative path when possible, otherwise the absolute path."""
    path = path.resolve()
    try:
        return str(path.relative_to(ROOT))
    except ValueError:
        return str(path)


def check_skill_usage(defined: Iterable[str], used: Iterable[str]) -> list[str]:
    defined_set, used_set = set(defined), set(used)
    errors = [f"undefined skill: {s}" for s in sorted(used_set - defined_set)]
    errors += [f"unused skill: {s}" for s in sorted(defined_set - used_set)]
    return errors


def finish(out: Path, data: Any, errors: list[str], summary: str) -> int:
    """Write data if there are no errors; report either way. Returns a process exit code."""
    if errors:
        sys.stderr.write("\n".join(errors) + "\n")
        return 1
    write_json(out, data)
    sys.stdout.write(f"wrote {display_path(out)} - {summary}\n")
    return 0
