# Stable BMAD installation and upgrades

**Always install the latest verified stable BMAD release at setup time.** Run `python3 <this-skill>/scripts/bmad_latest.py` to resolve npm's stable dist tag, then verify that version against the official GitHub release. At initial packaging both reported **7.2.0**, released December 4, 2026; that historical check is not a permanent version pin. Do not silently track a preview branch or use an old version when the current release cannot be checked.

Official sources:

- https://docs.bmad-method.org/start/install-bmad/
- https://github.com/bmad-code-org/BMAD-METHOD/releases/latest
- https://registry.npmjs.org/bmad-method/latest

BMAD v7 uses skills and a project runtime initialized by its `bmad` setup skill. Node 22+ and `uv` are required. The baseline is Core Tools and Method; Toolsmith carries the earlier builder capability. Preserve existing optional modules and inspect their own version compatibility. Some ecosystem modules, including Game Dev Studio, have independent release schedules.

For installation, substitute the verified version and tag in the official command, using the same release for all bundled modules:

```sh
npx --yes bmad-method@<version> install --directory <project> --modules 'core-tools#v<version>,method#v<version>,toolsmith#v<version>' --tools claude-code,codex,gemini-cli,antigravity --yes --no-telemetry
```

Then load the installed `bmad/SKILL.md` and `bmad/references/setup.md`. Use its `uv run .../setup.py --list-config-questions` before writing the runtime. Preserve existing answers; ask for pending answers once in a compact summary. Follow its setup invocation with approved answers, then run `--status`. Treat `current: false` and pending migrations honestly. Do not update unrelated external skills with an unscoped update command.

Before an upgrade, back up `_bmad/`, assistant skills/commands affected by installation, skill lock files, and the configured BMAD output folder. Verify the backup and keep a manifest. Exclude nested `.git`, dependencies, and runtime caches, while preserving links and original documents. Record an explicitly excluded helper worktree separately; never claim it was backed up. Leave application files and worktree changes untouched.

`python3 <this-skill>/scripts/backup.py --project-root <project>` creates and verifies a private archive of the standard paths and records exclusions. If `core.output_folder` points elsewhere, back up that configured location separately before proceeding. Keep backups outside the publication contents.

For a v6 project, the official migration guide requires a read-only inventory and a concrete plan before user approval. Preserve custom prompts, archived artifacts, project-specific document locations, and status identifiers. Existing project instructions can require changes to both a story and its parent backlog when a story closes; upgrading tooling never closes stories.

Do not delete v6 traces, move planning files, rewrite links, or run `migrate_v6.py --clean` as part of the baseline install. Prepare the official migration's plan and checklist first; perform the approved migration separately and verify every checklist item.
