---
name: shared-memory
description: Read and maintain project knowledge and assistant handoffs in the shared Obsidian vault, using the local Graphify code graph for code relationships. Use at project start, during related investigations, and before handing work to another assistant.
---

# Shared project memory

Read `.skill-setup.local.json` at the workspace root for the vault path and project namespace. These paths are local configuration. Never copy the vault or local state into the setup repository.

## Start and retrieve

1. Read the project's knowledge `index.md` and latest relevant handoff. Search before repeating an investigation: `python3 _skills/skill-setup/scripts/memory.py --project-root . search "<topic>" --limit 5`. Read only the relevant notes; verify dates and source references.
2. For code relationships, query the project's Graphify index using `_skills/veyrenth-dev-stack/scripts/stack.py graph-query "<topic>"`. If absent or stale for the relevant source, build it with `graph-build`. Read actual definitions and callers before changing code. Notes and inferred graph edges are navigation aids; source files and tests establish behavior.
3. Choose one assistant to own each edit scope. Before switching assistants, save the exact files, current state, evidence paths, open questions, and next action. Native assistant logins stay in their own tools. Gateway routing is optional and requires an explicitly chosen connection.

## Seed from existing knowledge

When the owner wants an assistant's existing knowledge in the vault, follow [seeding](../../references/obsidian-connectors.md): the owner exports and reviews the text, it is saved unchanged under `raw/`, then ingested into the wiki. Never fabricate an export or read chat history you were not given.

## Maintain a Karpathy-style wiki

The shared project folder contains:

- `raw/`: original sources provided or explicitly exported for this task. Preserve them unchanged. Record their origin. Never invent an export of unseen conversation history.
- `wiki/`: concise source-linked summaries, concepts, decisions, and troubleshooting notes, with stable Obsidian wikilinks. Keep fact, inference, and open question distinguishable. Preserve curated notes and record contradictions rather than silently choosing one.
- `handoffs/`: bounded work checkpoints with owner, scope, changed files, passing and failing checks, and next action.
- `index.md`: links to useful entry points.
- `log.md`: append-only record of ingests and meaningful changes.

After a source is added, extract the relevant knowledge into the wiki, cite the source path or URL, update related pages and the index, and append a short log entry. Save only durable, relevant facts; never ingest credentials, tokens, secrets, or private material outside the task's scope. Generated notes belong under the existing vault's `auto/` area. Keep project knowledge in its namespace, linking shared preferences rather than duplicating them.

Use `memory.py reindex` after direct Markdown edits. For searchable standalone findings, use `memory.py save --generated --folder 08-Reusable-Solutions --project <id> --title <title>` with the body on stdin. Existing curated notes are never replaced; append an update or create a new generated note instead.

## Finish

Save verified decisions and unresolved blockers, then write a short handoff when work will continue elsewhere. Update links that changed and check for missing sources or orphaned pages. A saved handoff is context, not authorization to resume paused work, launch a model, or bypass current project instructions.

The Obsidian graph represents note links. Graphify represents code relationships. Link important code findings from wiki notes to repository paths; keep graph files in their project's ignored state directory.
