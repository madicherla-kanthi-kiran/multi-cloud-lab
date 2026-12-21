#!/usr/bin/env python3
"""Check catalog completeness and concept templates; exit 1 on problems."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from multicloud.cli import main

if __name__ == "__main__":
    raise SystemExit(main(["validate"]))
