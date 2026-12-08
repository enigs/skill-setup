---
name: skill-setup
description: Bootstrap a new project or refresh its shared AI setup with the existing development skills, Obsidian memory, Graphify, and stable BMAD. Use for project onboarding and coordinated assistant setup.
---

# Project skill setup

Read the target project's instructions first. Preserve its language rules, custom skills, existing work, provider logins, and BMAD output. A setup request authorizes local setup, not new provider accounts, paid routes, unattended agents, or publication of private context.

## Prepare

Run `python3 <this-skill>/scripts/setup.py --project-root <project> --plan`. For a new folder, use an explicit absolute project path. For a multi-project request, inventory active workspaces first; avoid dependencies, vendor sources, backups, generated output, and duplicate worktrees. A repository inside a product workspace normally shares its parent's knowledge and BMAD runtime. Keep an existing independent child installation until its topology is understood.

Use the existing shared Obsidian vault when present. `--vault <path>` selects another. Keep durable cross-project preferences separate from project-specific knowledge. Use `--project-id <stable-name>` to distinguish projects with the same folder name.

## Install

Run `python3 <this-skill>/scripts/setup.py --project-root <project> --apply`. This installs missing skills, assistant discovery links, managed instruction sections, and a project knowledge scaffold. Existing files are preserved. Conflicting discovery entries stop the setup and are reported. `--runtime-source <existing _skills/.runtime>` reuses working local Graphify and OmniRoute binaries; their data remains project-local. Without one, the original bootstrap installs missing pinned runtimes.

Codex, Claude Code, Gemini CLI and Antigravity receive the same file-based workflow through AGENTS.md, CLAUDE.md, GEMINI.md and their skills folders. Other agents supporting `.agents/skills` can use it too. Report which executables are actually available; installed instructions do not prove account access or a live connection. New sessions load new skills.

Read [shared-memory](skills/shared-memory/SKILL.md) for the knowledge workflow and [sources](references/sources.md) for upstream versions and licenses. Obsidian's Markdown skills work directly with files. The optional Obsidian CLI requires its desktop app running with CLI enabled. Do not require Sync, Headless, a plugin account, or a gateway for local shared memory.

Read [loops](references/loops.md) for how loops run in every project and [Obsidian connectors](references/obsidian-connectors.md) for seeding the vault from an assistant's existing knowledge and connecting Claude, ChatGPT and Codex to it. Connector installation is an account-level choice the owner makes.

Install [the PRD workflow](skills/prd-workflow/SKILL.md) and [the completion loop](skills/ralph-loop/SKILL.md) with the baseline skills. Every PRD follows the owner's gated sequence: clarification, PRD, party-mode validation to 100/100, system documentation and interviews, architecture/ERD/function Markdown, design system documentation at 100/100, complete validated epics and detailed stories, annotated wireframe images embedded in UI stories with explicit control and conditional-visibility behavior, whole-flow specification acceptance at 100/100, then screen implementation and independent rendered-screen validation against that accepted baseline. Each gate uses the completion loop and independent evidence-backed acceptance.

## BMAD

BMAD is a required part of project onboarding. Read [BMAD setup](references/bmad.md), install it for a new project, or check and update an existing installation within the requested setup scope. **The required version is the latest stable BMAD at setup time.** Run `python3 <this-skill>/scripts/bmad_latest.py` and verify the corresponding official release, then use that version for the installer and every bundled module ref. Historical version numbers in this repository are verification records, not a permanent pin. Preserve legacy modules and artifacts, and follow the official setup and migration guides. Framework installation and planning-artifact migration are separate operations. Do not describe a migration as complete just because new skills exist.

## Verify

Run the setup again with `--check`. To bring a project that already has older copies of the owned skills up to date, run `--apply --refresh`: it saves every replaced file under `.skill-setup-backups/` first. Check skill discovery, shared-vault paths, and Graphify runtime availability. Test memory with a temporary vault before touching user notes. Build a code graph only for the project being worked on, then query one actual code relationship and inspect its source. Large workspaces can build their graphs when relevant work starts.

Report installed skills, BMAD runtime versions, checks, backup locations, unavailable tools, and any pending migration or configuration. Never claim every model shares unsaved chat history: continuity comes from reading and saving the shared notes.
