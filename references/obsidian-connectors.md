# One memory for every assistant: seed, wiki, connectors

Pattern: one Obsidian vault is a folder you own. Every assistant reads and writes the same Markdown, so switching models does not reset what the system knows. Obsidian published official connectors for AI agents on 2026-11-25 ([help page](https://obsidian.md/help/connectors)). This setup already uses the same shape: `raw/` sources, a linked `wiki/` maintained by assistants (Karpathy's LLM Wiki pattern), `index.md`, `log.md`, and `handoffs/`.

## 1. Seed the vault

Run once per person and once per project. Seeding is the owner's action. Assistants never invent an export of conversation history they cannot see.

1. Ask the assistant that knows the most (its memory feature, project knowledge, or your own notes) to write down everything relevant: working preferences, tools, conventions, project background, recurring decisions.
2. Review the text. Remove credentials, tokens, private keys, personal identifiers, and anything outside the task's scope. The memory tools refuse secret-looking content, but review it yourself.
3. Save each source unchanged as `raw/<source>-<yyyy-mm-dd>.md` in the project's knowledge folder (or the shared preferences area for cross-project facts). Add one line with its origin.

## 2. Build the wiki

Ask any assistant to ingest the new raw sources following `skills/shared-memory/SKILL.md`: summarize into `wiki/` pages with `[[wikilinks]]` and a cited source path, keep fact, inference and open question apart, record contradictions instead of choosing silently, update `index.md`, append to `log.md`. Raw files stay untouched. Run `memory.py reindex` after direct edits.

## 3. Connect the assistants

Local files need no connector: Claude Code, Codex, Gemini CLI and Antigravity already read the vault through the installed skills and `agent-memory`. Connectors are optional, for apps where the assistant cannot read your disk.

Per Obsidian's help page (verified 2026-12-06):

- Claude Code: `claude plugin marketplace add obsidianmd/obsidian-skills`, then `claude plugin install obsidian@obsidian-skills`. Update later with `claude plugin update obsidian@obsidian-skills`.
- Claude app: add "Obsidian" from the Claude plugin directory.
- ChatGPT, Codex and Dots: add "Obsidian" from the ChatGPT plugin directory.
- Other agents: `npx skills add https://github.com/obsidianmd/obsidian-skills`.

Notes from the page:

- The connectors are skills, not an MCP server. Obsidian states it has no official MCP server.
- The Markdown, Bases and Canvas skills only describe file formats, so they work with any assistant that can read and write files in the vault.
- `obsidian-cli` needs the desktop app running with the CLI turned on, and an agent that can run commands locally. It does not work in cloud-hosted agents such as Muse.
- Privacy: notes an agent reads become part of that conversation and are processed by that provider. Do not point a cloud assistant at a vault holding sensitive notes.

The official skills are the same ones bundled under `assets/obsidian/skills`, so installing the connector adds a second copy of the same material. Installing a connector is an account-level choice. Setup never does it for you.
