import pytest
from jsonpath_lite.diff import flatten, diff, count_at


def test_flatten():
    out = flatten({"a": {"b": 1}, "xs": [10, 20]})
    assert out == {"a.b": 1, "xs[0]": 10, "xs[1]": 20}


def test_diff():
    a = {"x": 1, "keep": 2, "gone": 3}
    b = {"x": 9, "keep": 2, "new": 7}
    d = diff(a, b)
    assert d["added"] == ["new"]
    assert d["removed"] == ["gone"]
    assert d["changed"] == ["x"]


def test_diff_no_changes():
    d = diff({"a": [1, 2]}, {"a": [1, 2]})
    assert d == {"added": [], "removed": [], "changed": []}


def test_count_at():
    data = {"items": [{"id": 1}, {"id": 2}]}
    assert count_at(data, "items[*].id") == 2
