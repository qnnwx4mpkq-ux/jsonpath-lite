"""Command-line interface for JSONPathLite."""
from __future__ import annotations

import argparse
import json
import sys
from typing import Optional

from .core import PathError, query, render_text

__version__ = "0.2.0"


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="jplite",
        description="Query JSON with dotted paths, indices, wildcards and filters.",
    )
    parser.add_argument("--version", action="version", version=f"jplite {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)

    q = sub.add_parser("get", help="query a JSON document")
    q.add_argument("file", help="JSON file (or - for stdin)")
    q.add_argument("path", help="path expression, e.g. users[0].name")
    q.add_argument("-f", "--format", choices=["text", "json"], default="json")
    q.add_argument("--expect", type=int, default=None,
                   help="exit 1 if match count differs from N (CI assertion)")

    d = sub.add_parser("diff", help="structural diff of two JSON files (v0.2)")
    d.add_argument("a")
    d.add_argument("b")
    d.add_argument("--fail-on-change", action="store_true",
                   help="exit 1 if any path added/removed/changed")
    return parser


def main(argv: Optional[list] = None) -> int:
    args = build_parser().parse_args(argv)
    if args.command == "diff":
        from .diff import diff
        try:
            with open(args.a, encoding="utf-8") as f: a = json.load(f)
            with open(args.b, encoding="utf-8") as f: b = json.load(f)
        except (OSError, json.JSONDecodeError) as exc:
            print(f"error: {exc}", file=sys.stderr)
            return 2
        result = diff(a, b)
        print(json.dumps(result, indent=2))
        if args.fail_on_change and any(result.values()):
            return 1
        return 0
    try:
        if args.file == "-":
            data = json.load(sys.stdin)
        else:
            with open(args.file, encoding="utf-8") as fh:
                data = json.load(fh)
        values = query(data, args.path)
    except (OSError, ValueError, PathError, json.JSONDecodeError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    if args.format == "json":
        print(json.dumps(values, indent=2, ensure_ascii=False))
    else:
        print(render_text(args.path, values))
    if args.expect is not None and len(values) != args.expect:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
