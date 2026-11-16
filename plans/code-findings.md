# Code Findings

Findings from a full read of the working tree on 2026-11-12: every source, spec, config, plan and test file.

Nothing was run and no tests were executed. The findings come from reading the code, plus the installed `anthropic` SDK, `rosetree`, `pygtrie` and stdlib `posixpath` sources.

Each finding was rechecked against the working tree on 2026-11-16. Findings resolved or withdrawn since the first read are removed, and the rest are renumbered.

## Spec and implementation mismatches

1. **`UsageTotals.cost` ignores web search and fetch requests** (`packages/model-io/src/model_io/usage.py:85`). Cost is silently low when they are non-zero, although `cost` returns `None` in the other cases it cannot price: unattributed cache writes and a missing cache-write rate. Decided: `cost` should not ignore these requests; their cost is to be included.

## Dependency order

An arrow from A to B means A should be settled before B. Findings with no arrows can be done in any order.

```mermaid
flowchart TD
    F1["1: cost ignores web search and fetch"]
```
