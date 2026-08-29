#!/usr/bin/env python3
"""Build deterministic package manifests without following links."""

from __future__ import annotations

import argparse
import hashlib
import json
import stat
import sys
from pathlib import Path


EXCLUDED = {".git", "__pycache__", "node_modules", ".venv", ".pytest_cache"}


def digest(path: Path) -> str:
    value = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            value.update(chunk)
    return value.hexdigest()


def build(root: Path) -> dict[str, object]:
    files: list[dict[str, object]] = []
    total = 0
    for path in sorted(root.rglob("*")):
        rel = path.relative_to(root)
        if any(part in EXCLUDED for part in rel.parts):
            raise ValueError(f"forbidden path: {rel}")
        info = path.lstat()
        if stat.S_ISLNK(info.st_mode):
            raise ValueError(f"symlink not allowed: {rel}")
        if not path.is_file():
            continue
        if info.st_nlink > 1:
            raise ValueError(f"hardlink not allowed: {rel}")
        total += info.st_size
        files.append({"path": rel.as_posix(), "size": info.st_size, "sha256": digest(path)})
    if total >= 10 * 1024 * 1024:
        raise ValueError(f"package exceeds 10 MB: {total}")
    return {"schema_version": "package_manifest/v1", "package": root.name, "total_size": total, "files": files}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("root", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    try:
        result = build(args.root.resolve())
    except (OSError, ValueError) as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        return 1
    rendered = json.dumps(result, ensure_ascii=False, indent=2) + "\n"
    if args.output:
        args.output.write_text(rendered, encoding="utf-8")
    else:
        print(rendered, end="")
    return 0


if __name__ == "__main__":
    sys.exit(main())
