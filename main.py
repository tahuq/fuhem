#!/usr/bin/env python3
"""fuhem: Reports FROM lines whose image has no tag or uses the moving latest tag.

Usage: python3 main.py [--json] [--quiet] [--max N] FILE [FILE ...]
Exit status: 0 nothing found, 1 findings, 2 a file could not be read.
MIT License. See LICENSE.
"""
import argparse
import json
import os
import sys

import re

FROM = re.compile(r"^\s*FROM\s+(?:--platform=\S+\s+)?(\S+)(?:\s+AS\s+(\S+))?", re.I)


def check(text, base="."):
    """Return (line, message) for base images that are not pinned."""
    out, stages = [], set()
    for n, raw in enumerate(text.splitlines(), 1):
        m = FROM.match(raw)
        if not m:
            continue
        image, alias = m.group(1), m.group(2)
        plain = image.lower() in stages or image == "scratch" or "$" in image or "@sha256:" in image
        if not plain:
            tag = image.rsplit("/", 1)[-1].partition(":")[2]
            if not tag:
                out.append((n, f"image {image} has no tag (defaults to latest)"))
            elif tag == "latest":
                out.append((n, f"image {image} uses the latest tag"))
        if alias:
            stages.add(alias.lower())
    return out



def main(argv=None):
    ap = argparse.ArgumentParser(prog="fuhem", description="Reports FROM lines whose image has no tag or uses the moving latest tag.")
    ap.add_argument("files", nargs="+", help="files to check ('-' reads standard input)")
    ap.add_argument("--json", action="store_true", help="print one JSON object per finding")
    ap.add_argument("--quiet", action="store_true", help="print nothing; only set the exit status")
    ap.add_argument("--max", type=int, default=0, metavar="N", help="stop after N findings (0 = no limit)")
    args = ap.parse_args(argv)
    total = 0
    for path in args.files:
        try:
            text = sys.stdin.read() if path == "-" else open(path, encoding="utf-8").read()
        except (OSError, UnicodeDecodeError) as e:
            print(f"fuhem: {path}: {e}", file=sys.stderr)
            return 2
        base = "." if path == "-" else os.path.dirname(path) or "."
        for line, message in sorted(check(text, base)):
            total += 1
            if not args.quiet:
                if args.json:
                    print(json.dumps({"file": path, "line": line, "message": message}))
                else:
                    print(f"{path}:{line}: {message}")
            if args.max and total >= args.max:
                return 1
    return 1 if total else 0


if __name__ == "__main__":
    sys.exit(main())
