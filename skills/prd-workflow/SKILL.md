---
name: prd-workflow
description: Run the owner's gated product planning process from PRD through epics, detailed stories, annotated wireframes, validated flows, and screen implementation, with party-mode review and evidence-backed completion loops. Use for every new PRD or full product planning request.
---

# Required product planning workflow

Follow the stages below in order. Preserve the project's canonical document locations. Before starting, check the current stable BMAD release and its installed skills; use that release's supported agents and workflows rather than deprecated skill names. Apply `_skills/language.md`, project instructions, and `_skills/ralph-loop/SKILL.md`.

This procedure is the owner's default for every PRD request. Begin with clarifying questions every time, even when the brief looks complete. Ask only questions that change the output, and wait for their answers before drafting. Confirm scope, users, outcomes, constraints, integrations, and known evidence. Inspect existing project knowledge first so questions do not ask for facts already available.

## 1. PRD and party-mode validation

Write the PRD feature by feature, with requirements, user roles, outcomes, boundaries, and testable acceptance criteria. Use the current BMAD PM/facilitation workflow.

Run BMAD party mode to challenge the PRD with relevant product, UX, architecture, engineering, and test perspectives. Record the findings, affected requirements, evidence, and score. Repair every failed criterion and repeat validation until the PRD receives **100/100**. Independent acceptance reviews the actual document and evidence; a single assistant acting out several personas alone does not establish independent acceptance.

Only then advance. A later interview or technical discovery that changes the PRD invalidates its affected acceptance results and sends it through validation again.

## 2. System documentation and interviews

Create and maintain the six required planning deliverables: the feature-level PRD, technical requirements document, app flow, design brief, background/data schema, and implementation plan. At this stage the implementation plan describes sequencing, risks, validation, and dependencies. Complete epics and stories before creating their wireframes or implementing screens.

Conduct system interviews with the owner or appropriate stakeholders to resolve workflows, roles, permissions, business rules, data, integrations, operations, exceptions, and nonfunctional requirements. Record real answers, open questions, and decisions with their source. Never invent interview answers or treat simulated stakeholder dialogue as a completed interview. Update and revalidate affected documentation when answers change it.

## 3. Architecture, ERD, and function documentation

Create architecture diagrams showing the system boundaries, components, integrations, and important interactions. Create an ERD consistent with the background schema, with entities, keys, cardinalities, ownership, and relevant constraints. Prefer versionable diagrams such as Mermaid where they fit the repository.

Create high-level function Markdown for each project or subsystem. Add per-file function documentation where it clarifies a contract or critical flow. Map responsibilities, inputs/outputs, callers, dependencies, permissions, and important failure behavior to actual or proposed source paths. Mark proposed behavior explicitly. Link these documents back to requirements and system flows.

## 4. Design system documentation

Document the design system before annotated wireframes or screen implementation. Both use this documentation rather than ad hoc styling. Start from what exists: the project's current tokens, components, brand assets, and the design brief. Reuse and record them rather than inventing parallel ones. Where the project has none, define the system with the owner and mark each proposed element as proposed.

Cover, at minimum: color, typography, spacing, radius, elevation, and motion tokens (with light/dark or other theme variants when relevant); layout grid and responsive breakpoints; the component inventory with variants, sizes, and every interactive and data state (default, hover, focus, active, disabled, loading, empty, error, success); form, table, navigation, feedback, and overlay patterns; iconography and imagery rules; accessibility requirements (contrast, focus order, keyboard use, touch targets, labels); and content and tone rules. Name each token and component once and map it to its actual or proposed code location, so screens, stories, and implementation share the same vocabulary. Prefer a versionable format that matches the repository (Markdown plus token files).

Trace the system back to the design brief, app flow, and technical requirements, and note any component a documented flow needs that the system lacks. Validate completeness, internal consistency, accessibility, and fit with the target surface through the acceptance loop. **The design system must pass at 100/100 before wireframe creation.** A later change to a token or component reopens only the affected wireframe, story, flow, and implemented-screen checks.

## 5. Complete epics and detailed stories

Create epics and stories from the accepted PRD, interviews, technical requirements, app flow, design system, architecture, ERD, function contracts, and implementation plan. Existing rendered screens may supply evidence, but screen implementation and acceptance are not prerequisites for authoring an epic or story.

Each epic defines its user outcome, complete journey, scope, requirement references, dependencies, acceptance criteria, and verification approach. Each story carries its epic and requirement IDs, entry conditions, user role and permissions, data/function contracts, intended screens and states, happy path, alternative paths, failures and recovery, dependencies, technical constraints, testable acceptance criteria, and verification plan. Preserve existing IDs and status conventions. Ground proposed file tasks in the actual codebase where one exists; do not close existing stories as a side effect of planning.

Complete the entire agreed epic/story set and trace every in-scope requirement and journey, including shared navigation and cross-epic dependencies. Resolve business-rule and contract contradictions before drawing wireframes. Record genuine unresolved owner decisions rather than inventing answers. Review functional completeness, consistency, ordering, and testability through party mode and independent acceptance at **100/100**. This gate accepts the requirements baseline, not visual completeness or implementation readiness. Wireframe and whole-flow acceptance remain required before coding.

Use [the story specification template](references/story-spec-template.md) to keep the later visual and interaction evidence beside its acceptance criteria. At this gate its visual sections may be explicitly pending; a pending image or behavior cannot pass the next gate.

## 6. Annotated wireframes and complete flow acceptance

Create and polish wireframes from the completed stories and accepted design system before building application screens. Embed actual image assets directly in each UI story using relative Markdown image embeds, with meaningful alt text and labeled callouts. A bare file link, screenshot filename, or prose placeholder is not an embedded wireframe. Shared wireframe assets can be embedded in several stories; keep one canonical asset instead of making duplicate images. Non-UI stories explicitly explain why an image is not applicable and reference any affected UI stories.

Each image needs a source/revision and readable callout IDs mapped to the story's interaction and visibility tables. Show the default layout and the meaningful alternate, responsive, loading, empty, error, success, and permission states required by the story. Record which image/state covers each condition; a state table may cover a behavioral detail that does not need a separate picture. Apply the project's media metadata-cleanup rule before hashing or accepting any produced image.

For every interactive control, including buttons, links, menus, fields, tabs, row actions, and keyboard actions, specify its trigger, prerequisites and role/platform guards, inputs and validation, action, exact destination or resulting state, visible result, pending/disabled behavior, failures, retry/cancel/back behavior, and preserved data/focus. Use stable screen, state, action, and story IDs instead of vague instructions such as "continue" or "open next page." State when each conditional section is visible, hidden, or disabled, the role/data/platform/async condition that changes it, and what the user sees when that condition is not met. Cover relevant duplicate submissions, session expiry, offline behavior, and external returns according to the existing requirements; do not invent product policies.

Walk the whole agreed flow against these annotated images and tables before coding: entry and exit, shared navigation, permissions, state transitions, cross-story handoffs, data consistency, keyboard/focus behavior, responsive layouts, and failure/recovery paths. Reconcile the PRD, contracts, stories, design system, inventory, and diagrams when they disagree. Maintain requirement-to-epic-to-story-to-wireframe/state/action traceability. Reuse current evidence and review only changed dependencies after a correction.

**Every applicable story, wireframe, and complete journey must independently pass at 100/100 before screen implementation starts.** Inspect the actual images and walk the documented transitions; an average score, source inspection, test count, or filename does not establish visual or flow acceptance. Record the polished specification revisions, reviewer findings and resolved decisions as the implementation baseline. An unresolved condition, destination, image requirement, or acceptance criterion keeps this gate incomplete.

## 7. Build screens against the accepted specification

Only after the complete specification gate passes, implement screens against the accepted stories, annotated wireframes, interaction/visibility tables, contracts, and design system. Do not use coding iterations to finish unspecified behavior. A newly discovered requirement gap reopens the affected specification and dependent checks before that behavior is implemented; record genuine owner decisions instead of guessing.

Validate actual rendered screens and interactions against that baseline, including every required state, control, responsive layout, accessibility requirement, and complete journey. Run meaningful automated and browser checks and inspect actual visual evidence. Polish implementation differences without introducing unapproved requirements or redesigning settled behavior. Keep prototype acceptance separate from production API, authentication, payment, and release evidence.

Every required screen and end-to-end flow must independently pass at **100/100** with current implementation evidence. Use the completion loop for implementation, independent review, corrections, and affected regressions. Preserve specification and implementation acceptance as separate records so a planning pass cannot be reported as a built or production-ready screen.

## Applying this order to existing work

Inventory and reuse existing epics, stories, contracts, images, implementation, and acceptance evidence. Do not restart the PRD or overwrite completed work simply to follow the new order. If implementation is already running, checkpoint and pause that implementation scope when the owner switches to this workflow; preserve its code and historical results. Create a separate planning checkpoint with the missing story, image, interaction, visibility, and flow criteria. Do not relabel old screen scores as specification acceptance or silently rewrite an earlier run's immutable criteria. Resume screen implementation only after the complete specification gate passes and any required owner decisions are resolved.

## Acceptance loop at each gate

Use `_skills/ralph-loop/SKILL.md` for the repeated review, repair, and revalidation. Keep one coordinator, immutable acceptance criteria for the approved scope, and a persistent checkpoint containing the task, checklist, findings, validation reports, and evidence. Give each worker and independent validator the same scoped prompt, criteria, loop skill, and checkpoint. Isolate writers and use independent work in parallel only when its prerequisites have passed.

Agree on the criterion-based rubric before scoring. A 100/100 result requires every applicable criterion to pass, independently reviewed evidence, zero unresolved blocking findings, and checks against the latest artifact revisions. Record artifact hashes or revisions, reviewer findings, and criterion results. A score label or completion promise is insufficient evidence. Do not lower criteria, omit failing checks, invent user answers, or keep old scores after their inputs change.

Fix only the failed scope, then revalidate the correction and relevant earlier passes. If a required answer, tool, permission, or evidence is unavailable, save the blocker and keep the gate incomplete. Respect owner pauses and iteration limits. Do not move to the next stage or start implementation through a failed gate.
