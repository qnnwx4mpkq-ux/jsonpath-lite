import pytest
from jsonpath_lite.core import PathError, parse, query, render_text


DATA = {
    "users": [
        {"name": "Alice", "role": "admin"},
        {"name": "Bob", "role": "user"},
    ],
    "meta": {"count": 2, "active": True},
}


def test_parse_simple():
    assert parse("users[0].name") == ["users", "[0]", "name"]
    assert parse("meta.count") == ["meta", "count"]


def test_parse_empty():
    with pytest.raises(PathError):
        parse("")


def test_query_dotted():
    assert query(DATA, "meta.count") == [2]


def test_query_index():
    assert query(DATA, "users[0].name") == ["Alice"]


def test_query_out_of_range():
    assert query(DATA, "users[9].name") == []


def test_query_wildcard():
    assert query(DATA, "users[*].name") == ["Alice", "Bob"]


def test_query_filter():
    assert query(DATA, "users[role=admin].name") == ["Alice"]


def test_query_missing_key():
    assert query(DATA, "meta.missing") == []


def test_render_text():
    txt = render_text("meta.count", [2])
    assert "Matches: 1" in txt and "2" in txt
