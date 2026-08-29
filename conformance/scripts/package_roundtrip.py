#!/usr/bin/env python3
"""Create and verify a safe deterministic ZIP in an explicit output directory."""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import tempfile
import zipfile
from pathlib import Path, PurePosixPath

try:
    from build_manifest import build
except ModuleNotFoundError:
    _manifest_path = Path(__file__).with_name("build_manifest.py")
    _spec = importlib.util.spec_from_file_location("build_manifest", _manifest_path)
    if _spec is None or _spec.loader is None:
        raise
    _module = importlib.util.module_from_spec(_spec)
    _spec.loader.exec_module(_module)
    build = _module.build


def canonical(value: object) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def safe_member(name: str) -> bool:
    item = PurePosixPath(name)
    return not item.is_absolute() and ".." not in item.parts and not name.startswith(("/", "\\"))


def run(package_root: Path, output: Path) -> dict[str, object]:
    before = build(package_root)
    output.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(output, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for entry in before["files"]:
            source = package_root / entry["path"]
            info = zipfile.ZipInfo(f"{package_root.name}/{entry['path']}")
            info.date_time = (1980, 1, 1, 0, 0, 0)
            info.external_attr = 0o100644 << 16
            archive.writestr(info, source.read_bytes())
    with tempfile.TemporaryDirectory(prefix="academic-skill-install-") as temporary:
        target = Path(temporary)
        with zipfile.ZipFile(output) as archive:
            if any(not safe_member(item.filename) for item in archive.infolist()):
                raise ValueError("unsafe ZIP member")
            archive.extractall(target)
        after = build(target / package_root.name)
    matched = canonical(before) == canonical(after)
    return {
        "status": "PASS" if matched else "FAIL",
        "package": package_root.name,
        "zip": output.name,
        "zip_sha256": hashlib.sha256(output.read_bytes()).hexdigest(),
        "manifest_equal": matched,
        "file_count": len(before["files"]),
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("package_root", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    try:
        result = run(args.package_root.resolve(), args.output.resolve())
    except (OSError, ValueError, zipfile.BadZipFile) as exc:
        print(json.dumps({"status": "FAIL", "error": str(exc)}, indent=2))
        return 1
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
