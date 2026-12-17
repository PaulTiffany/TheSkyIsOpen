"""Verify published assets, or check local source files and renders against the record."""
import argparse
import hashlib
import json
from pathlib import Path

root = Path(__file__).resolve().parent.parent
record = json.loads((root / "provenance/manifest.json").read_text(encoding="utf-8"))
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--all", action="store_true", help="require the complete local production set")
parser.add_argument("files", nargs="*", type=Path, help="local files to identify by content")
args = parser.parse_args()

def fingerprint(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()

def check():
    failed = 0
    entries = record["files"]
    if args.files:
        index = {item["sha256"]: item["path"] for item in entries}
        for path in args.files:
            name = index.get(fingerprint(path)) if path.is_file() else None
            print(path, "=>", name or "missing or unknown")
            failed += name is None
    else:
        for item in entries:
            if not (item["published"] or args.all):
                continue
            path = root / item["path"]
            ok = (path.is_file() and path.stat().st_size == item["bytes"]
                  and fingerprint(path) == item["sha256"])
            print("OK" if ok else "MISMATCH", item["path"])
            failed += not ok
    return int(failed != 0)

if __name__ == "__main__":
    raise SystemExit(check())
