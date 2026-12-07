"""Compare every field in dist/data.json back to claims.json and results/. Exit 1 on any difference."""
import hashlib
import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from project_data import build  # noqa: E402

DIST = os.path.join(os.path.dirname(__file__), "..", "dist", "data.json")


def main():
    data = json.load(open(DIST))
    shown_sha = data.pop("data_sha256", None)
    expected = build()
    problems = []
    for key in sorted(set(data) | set(expected)):
        if data.get(key) != expected.get(key):
            problems.append(f"field {key} differs from claims.json or results/")
    if shown_sha != hashlib.sha256(json.dumps(data, sort_keys=True).encode()).hexdigest():
        problems.append("data_sha256 does not match the projected body")
    for p in problems:
        print("FAIL", p)
    print("projection check", "FAIL" if problems else "PASS")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
