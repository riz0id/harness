---
name: python-docs-search
description: Search the llm-harness Sphinx API docs (commands, harness, model_io, sandbox, shell_lang, tool_io) and return JSON results. The search command rebuilds the docs itself when sources change. Use when you need to look up a class, function, module or behavior documented for the packages under packages/.
---

# Python docs search

Searches the Sphinx API docs for the packages under `packages/` (`commands`, `harness`, `model_io`, `sandbox`, `shell_lang`, `tool_io`). Run every command from the repository root.

## Search

```sh
uv run --all-packages --group docs python .claude/skills/python-docs-search/search_docs.py "model client stream" --limit 5
```

The script refreshes the docs before it searches. It hashes `docs/conf.py`, `docs/**/*.rst` and `packages/*/src/**/*.py`, and rebuilds only when that hash differs from the last build. A search after a source change is slower, because it rebuilds the docs first. Build output goes to stderr, so stdout is always JSON.

Output on stdout:

```json
{
  "query": "...",
  "terms": ["stemmed", "terms"],
  "total": 12,
  "results": [
    {"docname": "api/...", "title": "...", "score": 4, "path": "docs/_build/json/api/....fjson", "snippet": "..."}
  ]
}
```

- `total` is the number of matching pages. `results` holds the top `--limit` pages (default 10), highest score first.
- `score` is 3 for each query term found in a page title and 1 for each term found in the body.
- `snippet` is text around the first matching word. For the full page, read the `body` field of the `path` file. It holds the rendered HTML.
- Query errors go to stderr as JSON with exit code 1. A failed docs build exits non-zero, and its Sphinx output is on stderr.

## How matching works

- Words are split, lowercased and stemmed with Sphinx's English search language. Stop words and numbers are ignored.
- Every remaining word must match a page, so adding words narrows the results.
- Matching is on whole stemmed words. There is no partial matching, OR, phrase search or wildcard, so quotes are stripped.
- Class and function names work well as queries, for example `Sandbox` or `ModelClient`.

## Workflow

1. Search with specific words, starting with the class or function name.
2. Read the matching `snippet`. Open the `path` file or the source under `packages/` for more detail.
