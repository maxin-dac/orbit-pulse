"""Increment the patch component of the VERSION file and print the new version."""

from __future__ import annotations

import sys
from pathlib import Path

VERSION_PATH = Path(__file__).resolve().parent.parent / "VERSION"


def main() -> int:
    current = VERSION_PATH.read_text(encoding="utf-8").strip() or "0.0.0"
    parts = current.split(".")
    if len(parts) != 3 or not all(part.isdigit() for part in parts):
        print(f"Format de version inattendu : {current}", file=sys.stderr)
        return 1
    major, minor, patch = (int(part) for part in parts)
    new_version = f"{major}.{minor}.{patch + 1}"
    VERSION_PATH.write_text(new_version + "\n", encoding="utf-8")
    print(new_version)
    return 0


if __name__ == "__main__":
    sys.exit(main())
