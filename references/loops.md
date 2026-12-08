# How loops work in every project

A loop repeats implement, check, independent review and correction until every acceptance criterion passes with evidence. Every project gets the same skill (`_skills/ralph-loop/SKILL.md`) and the same procedure. The PRD workflow calls it at each gate.

## When to loop

- Loop when the owner asks for a loop or repeated validation, or when a PRD gate requires 100/100 acceptance.
- Do not loop for small, clear, reversible tasks, questions, or one-step edits. A loop needs explicit owner scope.
- Not the same as Claude Code's `/loop`, which reruns a prompt on an interval or self-paces. The completion loop has acceptance criteria and a stop condition.

## Roles

- **Coordinator:** one live session. Owns scope, exceptions and integration. Inspects real evidence, hands out correction tickets, and decides completion.
- **Worker:** implements one bounded, isolated write scope.
- **Validator:** a separate session that checks artifacts against the criteria. It never edits the candidate and never lowers a criterion.
- Claude Code uses subagents for worker and validator. Codex uses fresh native sessions, or the optional `ralph-codex.py` supervisor. Never start a nested supervisor.

## Files

One run directory per task, in the project's ignored state area (`_skills/.state/`):

| File | Purpose |
|---|---|
| `task.md` | the scoped task, nothing outside it |
| `criteria.json` | array of unique `{id, description}` testable criteria, fixed once approved |
| checklist | one line per criterion and check, updated after each result |
| findings | reviewer findings with evidence paths |
| validation report | per-criterion result, artifact hashes or revisions, score |

## The cycle

1. Write the task and criteria. Agree the rubric before scoring. Identify the artifact under review: requirements, stories, wireframes/flows, or implemented screens. A planning loop edits its documents and images, not application screens.
2. Worker produces or corrects the scoped artifact. Run local, deterministic checks first (tests, lint, build). Do not spend an inference call on a shell command.
3. A fresh validator inspects the actual artifacts, including annotated wireframe images during planning and rendered screens during implementation, and scores every criterion. 100/100 means all criteria pass on current evidence with no blocking finding.
4. Send focused correction tickets for failures. Re-run the relevant checks and earlier passes for regressions.
5. After repeated failures, diagnose the cause and change the approach. Do not sweep parameters or restart with a fresh budget.
6. Finish when the validator accepts and the coordinator verifies. Save durable findings and a handoff in the project's Obsidian wiki.

## Controls

- Iteration cap: the supervisor defaults to 12. Hitting the cap leaves the task incomplete. Report it, never relabel it done.
- Pause: `ralph-codex.py --run-dir <dir> --pause`, status with `--status`. A global `OFF` file under `~/.local/state/ralph/` overrides everything. Do not remove it without the owner's say.
- Missing evidence, unavailable tools, unanswered required questions or blocked permissions keep the gate incomplete. Never weaken the sandbox to force a pass.
- Managed child workers set `RALPH_MANAGED_CHILD=1` so they do not start their own continuation.
- Existing sessions do not hot-reload edited skills. Hand the loop skill, task, criteria and checkpoint to each new worker and validator explicitly.

## Keeping cost down

Local scripts for repeatable checks. Hash inputs and reuse unchanged results. Give workers a bounded handoff (about 1,200 tokens) and expect results in about ten lines plus evidence paths. Load only the relevant rules and changed files. Isolate writers, and run parallel work only when its prerequisites have passed. Use the owner's approved models and existing subscriptions, with no new paid route.

## Where it plugs in

PRD gates 1 to 7 each run this loop. Complete epics/stories first, then accept their annotated wireframes, control/visibility specifications, and complete journeys before screen implementation. Planning acceptance and implementation acceptance are separate. Existing work is preserved when switching order; pause the old implementation scope and create a new planning checkpoint instead of changing its immutable criteria. For other work, start one when the owner asks, using the same files and roles.
