---
name: sdd-plan
description: >-
  Use this skill when the user asks to plan a new feature, start a task, or create a specification plan. It standardizes the creation of active plans in the docs repository.
---

# SDD Plan Skill

When the user asks to plan a feature or execute a proposal from `docs/proposals/`, follow this technical planning procedure.

## Procedure

1. **Load Proposal & Scoped Context (Router First)**:
   * Consult the `docs/README.md` Router Table to identify **only** the relevant `docs/specs/*.md` and `docs/adrs/*.md` for the affected domains (do **not** scan `docs/archive/` or `docs/notes/`).
   * Read the target proposal in `docs/proposals/`, relevant `<repo>/AGENTS.md` files, and those scoped specs/ADRs. Check `docs/designs/<plan_stem>/` (matching the proposal's `YYYY-MM-DD_<name>` stem) for an optional UI design bundle (`ui_spec.md` and `prototype.html`):
     * **Full UI Flow** (design bundle present): Also read `ui_spec.md`, `prototype.html`, `DESIGN.md`, and `docs/specs/ui_design_guidelines.md`. Translate the approved visual hierarchy, component mapping (`Reuse → Extend → Localize → Create`), icons, semantic tokens, and edge states into `## 2. Technical Design` and `## 3. Task Checklist`, and reference the design bundle in `## 1. Context & Goal`.
     * **Simplified Flow** (no design bundle): Plan directly from the proposal and living specs *(also reading `DESIGN.md` when present and touching UI)*.

2. **Draft Active Plan**:
   * Before writing, check if the singleton `docs/plans/active_plan.md` already exists. If it exists (especially with unchecked `- [ ]` tasks), **stop, warn the user, and confirm** whether to finalize/archive it first via `sdd-finalize` before overwriting.
   * Create (or overwrite once confirmed) `docs/plans/active_plan.md` and link it under `## Active Work` in `docs/README.md`. Do not start writing code until this plan is created and approved.

3. **Format, Lean Technical Design & Vertical Slicing**:
   * **Portable Links**: Reference code paths with workspace-relative backticks (e.g., `` `backend/...` ``, `` `frontend/...` ``) and intra-`docs/` links with relative Markdown paths (`../specs/...`). **Never** embed machine-specific `file://` URIs.
   * **Lean Technical Design Discipline** (~100–180 lines target): Keep `## 2. Technical Design` focused on contracts, function/API signatures, architectural invariants, DB/schema shapes, file targets, and acceptance test cases. Do **not** paste full implementation bodies into the plan; keep code snippets `<= ~10` lines strictly for non-obvious schemas, SQL, or scripts.
   * **Vertical Task Slicing**: Pair backend tests inside Phase 1 and frontend tests inside Phase 2 (recommend test-first for pure logic and state machines), keeping Phase 3 strictly for cross-stack smoke/contract checks and final verification *(omit unused phases for single-stack changes)*. Whenever persistence models change, include an explicit DB migration safety task (`upgrade` → `downgrade -1` → `upgrade`, nullable/server-default safety for existing rows, FK/filter indexes).
   * The `active_plan.md` file MUST follow this structure:

    ```markdown
    # Active Implementation Plan: [Feature Name]

    - **Plan Stem**: `YYYY-MM-DD_<feature_name>`
    - **Target Specs**: `docs/specs/<spec>.md` *(or `None`)*

    ## 1. Context & Goal
    (Brief summary of what is being built and why, referencing the source proposal and, if present, `docs/designs/<plan_stem>/ui_spec.md`)

    ## 2. Technical Design
    (Contracts, API/schema shapes, signatures, invariants, UI component mapping, error handling, and acceptance test cases — avoid pasting full function bodies)

    ## 3. Task Checklist
    - [ ] Phase 1: Backend (Implementation + Tests)
      - [ ] Backend changes (Specific modules/signatures/endpoints)
      - [ ] *(If touching persistence models)* DB migration + safety check (`upgrade` -> `downgrade -1` -> `upgrade`, nullable/default safety, indexes)
      - [ ] Backend unit & integration tests (test-first for pure logic/state machines)
    - [ ] Phase 2: Frontend (Implementation + Tests)
      - [ ] Frontend stores, API clients, views & components
      - [ ] Frontend unit/component/i18n tests
    - [ ] Phase 3: Cross-Stack & Final Verification
      - [ ] Cross-repo contract parity & full-suite verification gates from each `<repo>/AGENTS.md`
    ```

4. **Review**: Present `docs/plans/active_plan.md` for user review and feedback.

5. **Handoff**: Once approved, notify the user that Stage 1 planning is locked and recommend clearing/resetting session context before starting Stage 2 (`sdd-implement`).
