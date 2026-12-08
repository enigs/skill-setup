# Story specification template

Use the project's existing story format and identifiers. Add the missing sections below rather than replacing established metadata, acceptance criteria, or history. Complete the functional sections before wireframing; complete and independently accept the visual and interaction sections before screen implementation. Mark non-applicable fields with a reason. An unresolved placeholder is not acceptance evidence.

## Outcome and scope

- Story and epic IDs, user outcome, requirement and journey references.
- Entry conditions, roles/permissions, platform, dependencies, and scope boundaries.
- Data invariants, function/API contracts, business rules, and source documents.
- Happy path, alternative paths, exits, failures, and recovery.
- Testable acceptance criteria and a verification method for each.

## Annotated wireframe images

Embed each required image here using a relative path, for example:

```markdown
![Story ID, screen and state, viewport, with labeled control callouts](relative/path/to/wireframe.png)
```

Record the image's canonical source, revision or hash, applicable viewport/platform, and state. Match its callout IDs to the tables below. Embed the same canonical image in each story that needs it instead of copying the asset. Add meaningful alternate layouts/states or reference their explicit state-table coverage. Non-UI stories explain why images do not apply and link affected UI stories. Apply required media metadata cleanup before recording hashes.

## Controls and interaction contracts

One row per interactive control, including keyboard actions. Shared behavior can reference a single authoritative contract, with the story's exact guard, context, and destination recorded here.

| Callout/action ID and label | Trigger and input/validation | Prerequisites and role/platform guards | Action and exact destination/state ID | Visible result and pending/disabled behavior | Failure, retry, cancel/back, preserved data/focus | Acceptance criterion and verification |
|---|---|---|---|---|---|---|

## Conditional sections and states

Describe default, loading, empty, error, success, permission, session, offline, and external-return conditions where required. Distinguish hidden from disabled; specify what changes the condition and what the user sees next.

| Section/state ID and wireframe callout | Visible/enabled when | Hidden/disabled when and alternative shown | Event or data transition | Result, recovery, and preserved context | Acceptance criterion and image/state coverage |
|---|---|---|---|---|---|

## Complete journey walkthrough

Give a concrete sequence of story/screen/state/action IDs from entry through success or exit. Include shared navigation, cross-story handoffs, authorization changes, failure/retry/cancel/back, and external returns. State which data, selected object, return location, and focus survive each transition. Check responsive and keyboard behavior. Resolve mismatches with the canonical requirements and contracts before coding.

## Traceability and acceptance evidence

Map each requirement and acceptance criterion to the epic, story, wireframe/state/action, contract, and verification evidence. Record open decisions with their owner and source; never invent an answer. Save independent reviewer findings, resolutions, accepted artifact revisions/hashes, and affected dependencies.

Track requirements-baseline acceptance, complete specification acceptance, and implementation acceptance separately. All applicable story/image/interaction/visibility/journey criteria must pass before screen implementation. After coding, record actual rendered-screen and automated/browser evidence separately; a wireframe pass does not prove a working screen.
