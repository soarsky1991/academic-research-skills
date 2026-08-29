#!/usr/bin/env python3
"""Emit a non-mutating optional-Origin capability receipt."""
from __future__ import annotations

import json
import hashlib
import platform
from pathlib import Path
import argparse


def main() -> int:
    root = Path(__file__).resolve().parents[2] / "examples" / "palmer-penguins"
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", type=Path, default=root / "penguins.csv")
    parser.add_argument("--profile", type=Path, default=root / "publication_figure_profile.json")
    args = parser.parse_args()
    system = platform.system()
    receipt = {"schema_version": "origin_adapter_receipt/v1", "project_id": "ACADEMIC-SKILL-001/palmer-penguins", "input_sha256": hashlib.sha256(args.input.read_bytes()).hexdigest(), "profile_sha256": hashlib.sha256(args.profile.read_bytes()).hexdigest(), "adapter_id": "origin-project-adapter/v1", "platform": system, "origin_detected": False, "status": "NOT_VERIFIED", "reason": "No separately authorized, verifiable Origin integration is configured; no .opju was read or created.", "external_actions": False}
    print(json.dumps(receipt, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
