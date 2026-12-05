# Sources and attribution

- Obsidian official skills: https://github.com/obsidianmd/obsidian-skills at `9c9560a870fd490b0e1a847f2c8401a50e2d931d`. Vendored under `assets/obsidian`, including the upstream MIT license. Only skill sources are included; optional CLI dependencies are not installed automatically.
- LLM Wiki pattern: https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f by Andrej Karpathy. The shared-memory workflow applies its original-sources, linked-wiki, index, log, and maintenance pattern. It is a workflow, not a required package or provider service.
- Existing project bootstrap: the owner's shared `veyrenth-dev-stack`, language, Ponytail, Caveman, Graphify and OmniRoute skills. Ponytail and Caveman retain their bundled upstream notices and licenses. The copied installer preserves existing files and pins its runtimes in `runtime-packages.json` and `graphify-requirements.txt`.
- Shared memory CLI: the owner's existing `agent-memory` helper. Markdown remains the durable source; its SQLite FTS index can be rebuilt locally. The project wrapper chooses a local index to work in restricted agent sandboxes.
- BMAD official installer and modules: https://github.com/bmad-code-org/BMAD-METHOD and https://github.com/bmad-code-org/bmad-installer. Installed separately, pinned to a stable release. No BMAD runtime, project documents, or private vault data is bundled here.

Copied upstream skill instructions retain their original punctuation and examples. Current project and owner instructions keep their normal priority.
