#!/usr/bin/env python3
"""Check that the committed consolidator output is what the consolidator makes now.

Usage: check_output.py COMMITTED_DIR FRESH_DIR

Compares the model and the data, leaving out what changes on every run: the
timestamp, the version stamp and the log of consolidation runs. Exits 1 and
says which part differs when the committed output is out of date.
"""
import json
import sys
from pathlib import Path

STAMPS = ("timestamp", "version")


def content(path: Path, kind: str):
    doc = json.loads(path.read_text(encoding="utf-8"))
    for key in STAMPS:
        doc.pop(key, None)
    if kind == "data":
        doc.get("data", {}).pop("change", None)
    return doc


def main() -> int:
    if len(sys.argv) != 3:
        print(__doc__.strip(), file=sys.stderr)
        return 2
    committed, fresh = Path(sys.argv[1]), Path(sys.argv[2])
    stale = []
    for name, kind in (("consolidated.schema.json", "model"), ("consolidated_data.json", "data")):
        if not (committed / name).exists():
            stale.append(f"{name} is missing")
        elif content(committed / name, kind) != content(fresh / name, kind):
            stale.append(f"{name} differs")
    if stale:
        print("The committed xframe/output is out of date: " + "; ".join(stale) + ".")
        print("Run the consolidator as AGENTS.md says and commit xframe/output with your change.")
        return 1
    print("The committed xframe/output matches the consolidator.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
