# JSONPathLite

> **Dependency-free JSON Query CLI** — dotted paths, array indices, wildcards and simple filters, with a CI assertion flag.

## The problem it solves

Piping `jq` into scripts is great, but sometimes you want a tiny, auditable query engine with no binary dependency and a built-in "assert N matches" gate for config tests. JSONPathLite parses a compact path grammar and returns every match, so config checks can live directly in CI.

## Install

```bash
pip install -e .
```

Python 3.9+, no runtime dependencies.

## Usage

```bash
cat > data.json <<'EOF'
{"users":[{"name":"Alice","role":"admin"},{"name":"Bob","role":"user"}]}
EOF

jplite get data.json 'users[0].name'
jplite get data.json 'users[*].name'
jplite get data.json 'users[role=admin].name' --format text

# CI assertion: fail if not exactly 1 admin
jplite get data.json 'users[role=admin]' --expect 1
```

## Path grammar

| Token | Meaning |
|---|---|
| `a.b` | nested key |
| `[0]` | array index |
| `[*]` | all values of a list/dict |
| `[key=value]` | keep items whose `key` equals `value` |

MIT licensed.

## v0.2 — structural diff

`jplite diff a.json b.json` reports added / removed / changed dotted paths, backed by
`jsonpath_lite.diff.flatten` and `diff`. Use `--fail-on-change` as a snapshot gate:

```bash
jplite diff old.json new.json --fail-on-change
```
