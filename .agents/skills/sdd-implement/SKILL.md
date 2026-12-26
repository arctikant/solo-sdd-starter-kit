---
name: sdd-implement
description: >-
  Use this skill when the user asks to implement, execute, or build the tasks in docs/plans/active_plan.md. It enforces disciplined, verified, step-by-step task execution and state tracking.
---

# SDD Implement Skill

When executing an active implementation plan, follow this disciplined execution procedure.

## Procedure

1. **Load Active Plan**: Read `docs/plans/active_plan.md` to identify the architectural contracts, boundaries, and the first unchecked task `- [ ]`. Read the `AGENTS.md` of each touched repository (`backend/AGENTS.md`, `frontend/AGENTS.md`, etc.) to load conventions, wiring checklists, and verification commands. For UI tasks *(when `DESIGN.md` is present)*, also follow `DESIGN.md`, `docs/specs/ui_design_guidelines.md` *(when present)*, and any UI design bundle (`docs/designs/<plan_stem>/ui_spec.md` + `prototype.html`) referenced by the active plan.

2. **Incremental Vertical Execution**:
   * Execute phases in vertical order across the phases present in `active_plan.md` (e.g., complete and verify Phase 1 Backend before starting Phase 2 Frontend in full-stack plans).
   * Write tests first when implementing pure domain logic, state machines, rate-limit scripts, or formatters/parsers.
   * Adhere strictly to code conventions and central wiring checklists in each touched `<repo>/AGENTS.md` (and `DESIGN.md` when present for UI work).

3. **Two-Speed Verification Gate**:
   * **Inner Loop (Per Task)**: Run fast targeted tests for the unit/component you just modified using the single-test command declared in the touched repo's `AGENTS.md`.
   * **Phase Boundary & Pre-Handoff Full Gate**: Execute the full verification suite declared in each touched repo's `AGENTS.md` in order before moving to the next phase and before final handoff:
     * **Typical order**: lint → format check → static type / architecture boundary check → full test suite.
     * **Persistence migrations** *(whenever migration files were added or modified)*: Verify rollback safety (`upgrade` → `downgrade -1` → `upgrade`), confirm new columns on populated tables are nullable or have safe defaults, and confirm FK/query filter indexes are present.
     * **UI changes** *(when `DESIGN.md` is present)*: Verify the `DESIGN.md` Visual Self-Review Checklist (supported theme parity, semantic tokens only, geometry & elevation rules, edge states) and visually inspect rendered screens via browser/Playwright when available.
   * Fix any lint, formatting, typing, boundary, migration, or test failures before proceeding.

4. **Update State**: Edit `docs/plans/active_plan.md` to mark completed tasks as checked `- [x]`.

5. **Handoff**: Once all checklist items in `active_plan.md` are completed and verified, notify the user. Suggest optional `sdd-review` (especially for frontend diffs, high-risk backend logic, migrations, concurrency, or multi-iteration fixes), and recommend clearing/resetting session context after manual QA before invoking `sdd-finalize` → `sdd-commit` in Stage 3.
