"""Minimal JSON path query engine: dotted keys, indices, wildcards, filters."""
from __future__ import annotations

import re
from typing import Any, List

__all__ = ["PathError", "parse", "query", "render_text"]

_TOKEN = re.compile(r"[^.\[\]]+|\[\d+\]|\[\*\]|\[[^=\]\]]+=[^\]]+\]")


class PathError(ValueError):
    pass


def parse(expr: str) -> List[str]:
    """Tokenize a path like `users[0].name` or `items[*].sku`."""
    if not expr or not expr.strip():
        raise PathError("path must not be empty")
    tokens = _TOKEN.findall(expr.strip())
    if not tokens or "".join(tokens).replace("[", "").replace("]", "") == "":
        raise PathError(f"cannot parse path: {expr}")
    return tokens


def _index(tok: str) -> int:
    return int(tok[1:-1])


def _filter(tok: str):
    body = tok[1:-1]
    key, _, val = body.partition("=")
    return key.strip(), val.strip()


def query(data: Any, expr: str) -> List[Any]:
    """Return all values matched by `expr` in `data`."""
    tokens = parse(expr)
    current: List[Any] = [data]
    for tok in tokens:
        nxt: List[Any] = []
        for node in current:
            if tok.startswith("["):
                if tok == "[*]":
                    if isinstance(node, dict):
                        nxt.extend(node.values())
                    elif isinstance(node, list):
                        nxt.extend(node)
                elif "=" in tok:
                    key, val = _filter(tok)
                    seq = node if isinstance(node, list) else [node] if isinstance(node, dict) else []
                    for item in seq:
                        if isinstance(item, dict) and str(item.get(key)) == val:
                            nxt.append(item)
                else:
                    i = _index(tok)
                    if isinstance(node, (list, str)):
                        try:
                            nxt.append(node[i])
                        except IndexError:
                            pass
            else:
                if isinstance(node, dict) and tok in node:
                    nxt.append(node[tok])
        current = nxt
        if not current:
            break
    return current


def render_text(expr: str, values: List[Any]) -> str:
    import json
    lines = ["JSONPathLite Query", "=" * 30, f"Path   : {expr}", f"Matches: {len(values)}"]
    for i, v in enumerate(values):
        lines.append(f"  [{i}] {json.dumps(v, ensure_ascii=False)}")
    return "\n".join(lines)
