"""Structure diff helpers added after the initial release."""
from __future__ import annotations

from typing import Any, Dict, List

from .core import query


def flatten(data: Any, prefix: str = "") -> Dict[str, Any]:
    """Flatten nested dicts/lists into {dotted_path: leaf_value}."""
    out: Dict[str, Any] = {}
    if isinstance(data, dict):
        for k, v in data.items():
            key = f"{prefix}.{k}" if prefix else k
            out.update(flatten(v, key))
    elif isinstance(data, list):
        for i, v in enumerate(data):
            out.update(flatten(v, f"{prefix}[{i}]"))
    else:
        out[prefix] = data
    return out


def diff(a: Any, b: Any) -> Dict[str, List[str]]:
    """Compare two JSON structures; return added/removed/changed dotted paths."""
    fa, fb = flatten(a), flatten(b)
    keys_a, keys_b = set(fa), set(fb)
    return {
        "added": sorted(keys_b - keys_a),
        "removed": sorted(keys_a - keys_b),
        "changed": sorted(k for k in keys_a & keys_b if fa[k] != fb[k]),
    }


def count_at(data: Any, expr: str) -> int:
    """Convenience: number of values matched by a path expression."""
    return len(query(data, expr))
