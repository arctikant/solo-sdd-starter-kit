---
name: sdd-finalize
description: >-
  Use this skill when the user states that a feature or plan is complete. It handles updating documentation, archiving the active plan, and syncing the system state.
---

# SDD Finalize Skill

When the user indicates that work on `docs/plans/active_plan.md` is complete and verified, follow this finalization and archiving procedure.

## Procedure

1. **Verify Completion**: Read `docs/plans/active_plan.md` to ensure all tasks are completed and verified `- [x]`, and note its `Plan Stem` and `Target Specs`.
2. **Sync Specs (Current Living State)**:
   * Update all `Target Specs` listed in `active_plan.md` plus any other affected files in `docs/specs/` (or copy `docs/specs/template.md` when introducing a new domain) so `docs/specs/` remains a 100% accurate snapshot of the current architecture.
   * Maintain spec standards:
     * **4-field YAML frontmatter**: `domain`, `status: active`, `code_paths`, and `adrs` (quote 4-digit ADR IDs, e.g., `["0001", "0002"]` or `[]`).
     * **Portable links**: Use workspace-relative backtick paths for code (e.g., `` `backend/...` ``, `` `frontend/...` ``) and relative Markdown links (`./other.md`, `../adrs/0001-...md`) for intra-`docs/` links. **Never** use `file://` URIs.
     * **Lean scaling (~250–300 line soft cap)**: Document contracts, state machines, invariants, and file pointers rather than pasting large code blocks.
   * If `docs/specs/ui_design_guidelines.md` exists and any shared UI primitive or layout shell was added, renamed, or removed, update its **UI Component Inventory** table.
   * If a new spec was created (or `code_paths` / ADRs changed), update the **Living Specifications** router table in `docs/README.md`.
3. **Log Architecture Decisions (ADR)**:
   * Evaluate whether the completed feature introduced a decision meeting **ALL THREE** criteria:
     1. *Hard to reverse?* (Meaningful cost to change later, e.g., technology lock-in, architectural shape)
     2. *Surprising without context?* (A future reader would wonder why it was done this way)
     3. *Result of a real trade-off?* (Genuine alternatives existed and one was picked for specific reasons)
   * If **all three** are true: Create an append-only ADR in `docs/adrs/NNNN-<decision_title>.md` using `docs/adrs/template.md`, link it in `docs/README.md` (`Architecture Decision Records`), and add its ID to the relevant spec frontmatter `adrs`.
   * If any of the three is missing: **Skip the ADR** (do not create unnecessary boilerplate).
4. **Archive & Clean Up**:
   * Use the full `<plan_stem>` (`YYYY-MM-DD_<name>`), extract its `YYYY-MM` prefix, and move `docs/plans/active_plan.md` to `docs/archive/YYYY-MM/<plan_stem>.md` (creating the `YYYY-MM/` folder if needed).
   * Delete the corresponding proposal `docs/proposals/<plan_stem>.md` (as it has now been implemented into living specs).
   * If a corresponding UI design bundle exists at `docs/designs/<plan_stem>/`, delete that temporary folder as well.
   * Clear implemented entries from `## Active Work` in `docs/README.md`. **Do NOT add archived plan links to `docs/README.md`.**
5. **Mandatory Hygiene Gate**:
   * Run `python3 docs/scripts/check_docs.py` and resolve any reported errors before continuing.
6. **Summary**: Provide the user with a concise summary of updated specs, archived plan location and `<plan_stem>` (ready for `sdd-commit`), newly logged ADRs (if any), and `check_docs.py` output.
