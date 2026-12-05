---
name: veyrenth-dev-stack
description: Always-on project setup check for Ponytail, Caveman, Graphify and OmniRoute, with the language engine applied before every response. Use the code navigation and implementation tools when relevant; game skill design and artwork retain their own workflows.
---

# Veyrenth development stack

Read `_skills/language.md` before every response. Follow the current user request and project instructions. Read only the additional guidance needed for the task. Run commands from the project root; the controller is `_skills/veyrenth-dev-stack/scripts/stack.py`.

For Veyrenth artwork, visual prompts, HUD/UI graphics or art review, read `_skills/veyrenth-art-direction/SKILL.md` and its relevant references first. It separates painted illustration, flat interface graphics and world-only outlined 2.5D. Art direction does not require code-graph construction or gateway routing.

## Start

At session start and before project work, run `python3 _skills/veyrenth-dev-stack/scripts/install.py --project-root .`. It checks the setup and installs only missing components. Use `--check` for a read-only check. Report an unavailable component accurately and continue work supported by the remaining tools. Do not repeatedly install, silently upgrade or claim that installed files are active in a running assistant.

For coding, read `_skills/ponytail/SKILL.md` and use its full mode: finish the requested change with the simplest correct implementation. Preserve validation, data integrity, accessibility and meaningful tests. Project comment rules take precedence over its suggested shortcut comments.

The project Caveman skill defers communication and response rules to `_skills/language.md`. It does not impose another tone, fragment style or response checklist.

## Find the relevant code

Use `_skills/graphify/SKILL.md` for relationship questions. If the graph is absent or the relevant source has changed, run:

```sh
python3 _skills/veyrenth-dev-stack/scripts/stack.py graph-build
```

Then query only the topic needed:

```sh
python3 _skills/veyrenth-dev-stack/scripts/stack.py graph-query "craft settlement"
```

The default graph is a local AST index of code. Research prose, media and protected PRD documents are excluded. Inferred graph edges are navigation evidence, not verified behavior. Read the actual definitions and callers before changing them. Use `rg` when the graph misses a language, a file or an exact value. A graph build is not a game balance simulation or a test-suite pass.

## Select the assistant connection

Native Codex and Claude Code use the existing subscription sign-ins. The launcher preserves them by default:

```sh
python3 _skills/veyrenth-dev-stack/scripts/stack.py launch codex
python3 _skills/veyrenth-dev-stack/scripts/stack.py launch claude
```

Read `_skills/omniroute/SKILL.md` only for gateway work. OmniRoute is optional and requires an explicitly selected provider/model plus its own authentication. Its OAuth connector support does not establish permission to consume subscription allowances. Consult [routing and subscription notes](references/routing.md) before connecting accounts. Do not read or copy native assistant token files, enable paid fallback, change default providers or compress project instructions merely to activate this stack.

## Finish

Run checks appropriate to the actual change. Report what changed, what passed, and any unresolved limitation briefly. Keep simulation and validation claims tied to saved evidence. Apply the project's `mdr` rule to any media produced or downloaded during the task.
