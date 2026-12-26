---
name: sdd-fix
description: >-
  Use for bug fixes and small localized UI/copy tweaks (~1-5 files) without proposal or active_plan ceremony. Enforces repro-test-first discipline, root-cause fixes, full-suite verification, and inline spec sync if invariants change.
---

# SDD Fix Skill (Fast / Bugfix Track)

Use this skill for targeted bug fixes and small localized UI/copy tweaks (~1–5 files) that do not warrant a full `sdd-propose` → `sdd-plan` lifecycle.

## Scope & Escalation Guard

* **In Scope**: Regressions, broken behavior, edge-case fixes, validation/error tweaks, and small localized UI or copy adjustments (~1–5 files).
* **Hard Escalation Rule**: Stop and escalate to `sdd-propose` / `sdd-plan` (plus `sdd-design-ui` when installed if visually complex) if discovery reveals any of the following:
  * Database schema or migration changes.
  * New API endpoints or cross-cutting architectural changes.
  * New screens or multi-component UI redesigns.

## Procedure

1. **Scoped Context Lookup**:
   * Consult the `docs/README.md` Router Table to read **only** the 1–2 `docs/specs/*.md` and `docs/adrs/*.md` relevant to the affected domain (do **not** scan `docs/archive/` or `docs/notes/`).
   * Read the `<repo>/AGENTS.md` (and `DESIGN.md` when present for UI tweaks) for every touched repository.

2. **Reproduce with a Failing Test First**:
   * For testable logic, API routes, stores, helpers, or UI regressions, write a focused failing regression test proving the bug **before** editing production code, and run it to confirm it fails for the expected reason.
   * If the fix is genuinely non-unit-testable (e.g., pure CSS/layout spacing, focus styling, container/build config), state why explicitly before applying the fix.

3. **Minimal Root-Cause Fix & Two-Speed Verification**:
   * Apply the smallest clean fix targeting the root cause while preserving repo conventions and `DESIGN.md` rules.
   * Iterate rapidly with the targeted single-test command declared in each touched repo's `AGENTS.md`.
   * Before handoff, run the **full verification suite** declared in each touched repo's `AGENTS.md` (lint → format check → static type / boundary check → full test suite).
   * For UI tweaks, also verify `DESIGN.md` compliance (supported themes, semantic tokens only, geometry & elevation rules) and inspect rendered views if browser/Playwright tools are available.

4. **Inline Spec Sync (Zero Ceremony)**:
   * Do **not** create `docs/proposals/`, `docs/plans/active_plan.md`, or `docs/archive/` entries.
   * Check `docs/README.md` and update affected `docs/specs/*.md` (or the UI Component Inventory in `docs/specs/ui_design_guidelines.md` when present) inline **only if** an observable invariant, API contract, error key, or UI component contract changed.
   * If any file under `docs/` was modified, run `python3 docs/scripts/check_docs.py` and resolve all errors.

5. **Handoff**:
   * Report the root cause, minimal fix, regression test(s) added/verified, full verification output, and whether any `docs/specs/*.md` needed an inline sync.
   * Suggest optional `sdd-review` (if frontend, concurrency, or high-risk logic was touched) and `sdd-commit` without a `Plan:` footer.
