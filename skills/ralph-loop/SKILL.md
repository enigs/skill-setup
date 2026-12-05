---
name: ralph-loop
description: Complete an explicitly requested goal through repeated implementation, independent review, correction, and evidence-based acceptance, with durable checkpoints and pause support.
---

# Evidence-gated completion loop

Use this workflow when the owner requests a loop, repeated validation, or continued work to a defined acceptance goal. The gated PRD workflow already calls for it at each acceptance stage. Ordinary questions do not start a loop.

## Define and persist

Keep one coordinator and one persistent run directory within the project's ignored state area. Save the scoped task in `task.md`, unique testable acceptance criteria in `criteria.json`, a checklist, findings, and a validation report. Preserve source documents, approved scope, owner pauses, model limits, accounts, and permissions. A loop does not authorize publication, account changes, paid routes, or additional project scope.

Attach this skill, the scoped task, immutable criteria, and checkpoint paths to every loop-enabled worker and independent validator. Existing sessions require that explicit handoff; editing a skill does not hot-reload a running assistant. Independent parallel work is useful only where prerequisites are satisfied and writers have separate ownership.

## Review and repair

1. Implement the bounded task and run the relevant checks.
2. Have an independent reviewer inspect actual artifacts and evidence against every criterion, including regressions in earlier passes. The reviewer does not edit the candidate or lower the criteria.
3. Score from the complete criterion results. **100/100 requires all criteria to pass with current evidence and no blocking finding.** For visual work, actual visual inspection and interaction evidence are required when the criterion calls for them.
4. Give the implementer focused correction tickets, fix failures, and repeat the relevant checks and independent review. Update the checkpoint after each meaningful result.
5. Finish only after independent acceptance and coordinator verification. Save durable findings and a handoff in the shared Obsidian project wiki.

Missing tests, unavailable tools, stale evidence, unanswered required questions, or blocked permissions remain incomplete. Diagnose repeated failures before changing the approach. Never reset budgets or checkpoints to hide a cap, invent evidence, or claim success from a promise string. Respect explicit pauses and resume only when authorized.

Use local scripts for repeatable checks, bounded context for new reasoning, and existing native subscriptions. Follow the owner's model ceilings, currently Sol for Codex and Sonnet for Claude. Free-provider advice is optional and limited to nonconfidential input. No paid fallback.

## Optional process supervisor

The bundled `scripts/ralph-codex.py` can supervise fresh native Codex workers and read-only validators when continued local process supervision is needed. A live interactive coordinator can also run the workflow directly; **never start a nested supervisor**. Confirm the installed Codex CLI supports the command flags before launch and choose an owner-approved model explicitly.

```sh
python3 <this-skill>/scripts/ralph-codex.py \
  --prompt-file /absolute/task.md \
  --criteria-file /absolute/criteria.json \
  --run-dir /absolute/persistent-run \
  --cwd /absolute/project \
  --model <approved-sol-model-id> \
  --task 'Only the approved task' \
  --max-iterations 12
```

Criteria JSON is a nonempty array of unique objects with `id` and `description`. The process preserves prompts, reports, process logs, and SHA-256 evidence. Native approval and sandbox controls remain in force. Worker permission denials stop the affected run; do not weaken the sandbox to force completion.

Use the same command with `--resume` only after the owner resumes paused or blocked work. Status and pause controls need only `--run-dir` plus `--status` or `--pause`. The global `~/.local/state/ralph/OFF` remains authoritative. Never remove it without authorization. A process that exits at its iteration cap leaves the task incomplete. Report whether a supervisor is actually running; an installed script is not a background service.
