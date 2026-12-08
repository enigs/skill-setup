# skill-setup

Reusable onboarding for Codex, Claude Code, Gemini CLI, Antigravity, and other agents that support shared skills.

It brings the existing language, Ponytail, Caveman, Graphify and OmniRoute setup into a project, adds official Obsidian skills, and gives the assistants one Karpathy-style project wiki and handoff workflow. Native provider sign-ins remain in their existing tools.

It also installs the owner's [PRD workflow](skills/prd-workflow/SKILL.md) and [completion loop](skills/ralph-loop/SKILL.md). Planning moves through PRD and party review, system documentation/interviews, diagrams and function documentation, design system documentation, complete epics and detailed stories, embedded annotated wireframes with control/state/visibility specifications, and whole-flow acceptance before screen implementation. Rendered screens are then built and independently validated against the accepted specification. Each gate repeats review and correction until its evidence-backed 100/100 acceptance.

## New project

```sh
git clone https://github.com/enigs/skill-setup.git
python3 skill-setup/scripts/setup.py --project-root /path/to/project --plan
python3 skill-setup/scripts/setup.py --project-root /path/to/project --apply
python3 skill-setup/scripts/setup.py --project-root /path/to/project --check
```

These commands install and verify the shared skills and memory setup. Complete onboarding with the required BMAD step below; its official setup asks for the project's configuration answers.

An existing Obsidian-compatible vault at `~/Documents/AI-Knowledge` is the default. Pass `--vault /path/to/vault` and optionally `--project-id my-project` to change it. The installer writes a local, ignored `.skill-setup.local.json` with the selected paths. Reuse an existing working tool environment with `--runtime-source /path/to/project/_skills/.runtime`; otherwise the original bootstrap installs missing pinned runtimes.

To install the setup skill through a skills client:

```sh
npx skills add enigs/skill-setup --skill skill-setup
```

Then ask the assistant to use `skill-setup` for the target project. New assistant sessions pick up newly installed skills.

## What is shared

Each project has its own `raw/`, `wiki/`, `handoffs/`, index, and log in the shared vault. Assistants retrieve relevant notes before working and save verified findings afterward. Graphify keeps a local code relationship index per project. Obsidian note links and code graph edges serve different purposes.

Local Markdown access works without an Obsidian account. Obsidian's optional CLI needs the desktop app running with CLI enabled. Account connections, paid model routes, automatic multi-agent execution, and hidden chat-history exports are outside bootstrap setup.

## BMAD

Always use the latest verified stable BMAD release. Run `python3 skill-setup/scripts/bmad_latest.py`, check the corresponding official release, and follow [the BMAD setup guide](references/bmad.md). Then run the official `bmad setup` and status checks in the project. Existing v6 artifacts and customizations are preserved until their migration plan is approved.

## Loops and connectors

[Loops](references/loops.md) explains how completion loops run in every project. [Obsidian connectors](references/obsidian-connectors.md) covers seeding the vault from an assistant's existing knowledge and connecting Claude, ChatGPT and Codex through Obsidian's official connectors. Update projects installed earlier with `setup.py --project-root <p> --apply --refresh`.

## Checks

```sh
python3 -m unittest discover -s tests -v
```

Bundled third-party skills keep their upstream licenses and notices. See [sources](references/sources.md).
