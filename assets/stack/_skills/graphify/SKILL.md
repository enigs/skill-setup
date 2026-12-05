---
name: graphify
description: Navigate Veyrenth code relationships with the installed local Graphify AST graph, including callers and dependencies. Use for code relationship queries or an explicit graph build; game research coverage and balance require their own evidence.
---

# Graphify for Veyrenth

Run from the project root with `python3 _skills/veyrenth-dev-stack/scripts/stack.py`.

- `doctor` checks the pinned CLI and graph.
- `graph-build` extracts code locally, without an API key, semantic model calls or an HTML gallery.
- `graph-query "question"` queries the graph with a bounded response.
- `graph-serve` exposes the same graph over local MCP stdio.

The index lives in `_skills/.state/project/graphify-out`. Rebuild after relevant source changes. Read referenced source files to verify an answer; EXTRACTED and INFERRED describe different evidence. Unindexed languages and research prose still need `rg` and direct reading. Preserve existing project policies and protected PRD files.

The installed upstream CLI is Graphify Labs' `graphifyy`; its pinned text source and license are in `_skills/_vendor/graphify`. Host-neutral commands here replace upstream automatic installer steps, global hooks and automatic semantic extraction.
