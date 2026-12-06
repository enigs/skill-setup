---
name: prd-workflow
description: Run the owner's gated product planning process from PRD through a documented design system, validated screens, epics, and detailed stories, with party-mode review and evidence-backed completion loops. Use for every new PRD or full product planning request.
---

# Required product planning workflow

Follow the stages below in order. Preserve the project's canonical document locations. Before starting, check the current stable BMAD release and its installed skills; use that release's supported agents and workflows rather than deprecated skill names. Apply `_skills/language.md`, project instructions, and `_skills/ralph-loop/SKILL.md`.

This procedure is the owner's default for every PRD request. Begin with clarifying questions every time, even when the brief looks complete. Ask only questions that change the output, and wait for their answers before drafting. Confirm scope, users, outcomes, constraints, integrations, and known evidence. Inspect existing project knowledge first so questions do not ask for facts already available.

## 1. PRD and party-mode validation

Write the PRD feature by feature, with requirements, user roles, outcomes, boundaries, and testable acceptance criteria. Use the current BMAD PM/facilitation workflow.

Run BMAD party mode to challenge the PRD with relevant product, UX, architecture, engineering, and test perspectives. Record the findings, affected requirements, evidence, and score. Repair every failed criterion and repeat validation until the PRD receives **100/100**. Independent acceptance reviews the actual document and evidence; a single assistant acting out several personas alone does not establish independent acceptance.

Only then advance. A later interview or technical discovery that changes the PRD invalidates its affected acceptance results and sends it through validation again.

## 2. System documentation and interviews

Create and maintain the six required planning deliverables: the feature-level PRD, technical requirements document, app flow, design brief, background/data schema, and implementation plan. At this stage the implementation plan describes sequencing, risks, validation, and dependencies; epic and story authoring comes after screen acceptance.

Conduct system interviews with the owner or appropriate stakeholders to resolve workflows, roles, permissions, business rules, data, integrations, operations, exceptions, and nonfunctional requirements. Record real answers, open questions, and decisions with their source. Never invent interview answers or treat simulated stakeholder dialogue as a completed interview. Update and revalidate affected documentation when answers change it.

## 3. Architecture, ERD, and function documentation

Create architecture diagrams showing the system boundaries, components, integrations, and important interactions. Create an ERD consistent with the background schema, with entities, keys, cardinalities, ownership, and relevant constraints. Prefer versionable diagrams such as Mermaid where they fit the repository.

Create high-level function Markdown for each project or subsystem. Add per-file function documentation where it clarifies a contract or critical flow. Map responsibilities, inputs/outputs, callers, dependencies, permissions, and important failure behavior to actual or proposed source paths. Mark proposed behavior explicitly. Link these documents back to requirements and system flows.

## 4. Design system documentation

Document the design system before any screen is created. Screens are built from this documentation, never from ad hoc styling. Start from what exists: the project's current tokens, components, brand assets, and the design brief. Reuse and record them rather than inventing parallel ones. Where the project has none, define the system with the owner and mark each proposed element as proposed.

Cover, at minimum: color, typography, spacing, radius, elevation, and motion tokens (with light/dark or other theme variants when relevant); layout grid and responsive breakpoints; the component inventory with variants, sizes, and every interactive and data state (default, hover, focus, active, disabled, loading, empty, error, success); form, table, navigation, feedback, and overlay patterns; iconography and imagery rules; accessibility requirements (contrast, focus order, keyboard use, touch targets, labels); and content and tone rules. Name each token and component once and map it to its actual or proposed code location, so screens, stories, and implementation share the same vocabulary. Prefer a versionable format that matches the repository (Markdown plus token files).

Trace the system back to the design brief, app flow, and technical requirements, and note any component a documented flow needs that the system lacks. Validate completeness, internal consistency, accessibility, and fit with the target surface through the acceptance loop. **The design system must pass at 100/100 before screen creation.** A later change to a token or component reopens the checks of every accepted screen that uses it.

## 5. Screens and complete flow validation

Create the required screens and connected user journeys using only the accepted design system and the selected prototype or application surface. A screen needing an element the system lacks sends that element back through design system documentation first. Include the states needed by the documented flows, permissions, and exceptions.

Validate every screen against the PRD, interviews, technical requirements, app flow, design brief, design system, architecture, ERD, function documentation, and implementation plan. Walk the complete user journeys and verify navigation, transitions, data consistency, and the relevant error and recovery paths. Inspect actual rendered screens and interactions; source code or a screenshot filename alone is insufficient visual evidence.

When anything disagrees, reconcile the relevant documents, diagrams, schema, function contracts, and screens, then rerun the affected checks and flow validation. Keep one requirement-to-document-to-screen traceability matrix. **Every required screen and every end-to-end flow must independently pass at 100/100 before epic creation.** An average of screen scores does not pass a failing screen.

## 6. Epics and their validation

Create epics only after the accepted screen and flow baseline. Derive them from the complete approved documentation and screen set, including architecture, ERD, high-level functions, dependencies, and nonfunctional requirements.

Each epic needs its outcome, scope, requirement/document/screen references, acceptance criteria, dependencies, and verification approach. Validate coverage, consistency, dependency order, and feasibility. Repair gaps and repeat party-mode and independent acceptance until every epic passes at **100/100**. A changed upstream baseline reopens the affected epic checks.

## 7. Detailed stories and their validation

Create detailed stories from the validated epics and all approved documentation. Each story carries its epic and requirement IDs, relevant screen/flow and diagram references, data and function contracts, permissions, edge cases, dependencies, technical constraints, testable acceptance criteria, and verification plan. Ground proposed file-level tasks in the actual codebase when one exists.

Validate every story and the story set against the complete baseline, including requirement coverage, epic scope, screen behaviors, data invariants, ordering, and testability. Resolve contradictions and omissions, then repeat validation until every story and the complete set pass at **100/100**. Preserve existing identifier conventions; do not close existing stories as a side effect of planning.

## Acceptance loop at each gate

Use `_skills/ralph-loop/SKILL.md` for the repeated review, repair, and revalidation. Keep one coordinator, immutable acceptance criteria for the approved scope, and a persistent checkpoint containing the task, checklist, findings, validation reports, and evidence. Give each worker and independent validator the same scoped prompt, criteria, loop skill, and checkpoint. Isolate writers and use independent work in parallel only when its prerequisites have passed.

Agree on the criterion-based rubric before scoring. A 100/100 result requires every applicable criterion to pass, independently reviewed evidence, zero unresolved blocking findings, and checks against the latest artifact revisions. Record artifact hashes or revisions, reviewer findings, and criterion results. A score label or completion promise is insufficient evidence. Do not lower criteria, omit failing checks, invent user answers, or keep old scores after their inputs change.

Fix only the failed scope, then revalidate the correction and relevant earlier passes. If a required answer, tool, permission, or evidence is unavailable, save the blocker and keep the gate incomplete. Respect owner pauses and iteration limits. Do not move to the next stage or start implementation through a failed gate.
