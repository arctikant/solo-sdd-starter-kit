# SDD Lifecycle Workflow

This project uses a lean Spec-Driven Development (SDD) workflow to manage features and knowledge base state across solo and agentic development. It supports **three flows** so you get visual alignment on UI-heavy work without adding overhead to simpler features or bug fixes:

* **Simplified Flow** *(backend features, refactors, multi-file changes)*: `sdd-propose` → `sdd-plan` → `sdd-implement` → *(`sdd-review`)* → `sdd-finalize` → `sdd-commit`
* **Full UI Flow** *(new screens, complex interactions, visual redesigns)*: `sdd-propose` → **`sdd-design-ui`** → `sdd-plan` → `sdd-implement` → *(`sdd-review`)* → `sdd-finalize` → `sdd-commit`
* **Fast / Bugfix Track** *(bug fixes & small localized UI/copy tweaks, ~1–5 files)*: `sdd-fix` → *(`sdd-review`)* → `sdd-commit` *(no proposal, `active_plan.md`, or archive entry)*

## Recommended 3-Stage Session Cadence

To avoid context rot across long features, reset/clear your agent session at stage boundaries using `docs/` artifacts as clean handoffs:

* **Stage 1 (Design & Plan)**: `sdd-propose` → *(optional `sdd-design-ui`)* → `sdd-plan` → review & lock `active_plan.md` → **clear session context**.
* **Stage 2 (Build & Verify)**: `sdd-implement` → live QA/adjustments + *(optional `sdd-review`)* → **clear session context**.
* **Stage 3 (Sync & Ship)**: `sdd-finalize` → `sdd-commit`.

## 1. Ideation & Discovery

Brainstorm, explore requirements, and design solutions with the agent using the design tree & grilling technique.

* **Trigger**: "I have an idea / Let's propose X."
* **Agent Skill Used**: `sdd-propose`
* **Action**: The agent searches existing code, conducts a structured interview with recommended answers, and generates a comprehensive proposal (containing both requirements and technical architecture) in `docs/proposals/`.

## 2. UI Design Exploration *(Optional — Full UI Flow)*

Translate the proposal (and any user sketches/descriptions) into an explored, approved visual design and component map before technical planning.

* **Trigger**: "Design the UI for proposal Y / Let's run `sdd-design-ui`."
* **Agent Skill Used**: `sdd-design-ui`
* **Action**: The agent reads the proposal, `DESIGN.md`, and `docs/specs/ui_design_guidelines.md`, explores 2–3 distinct system-compliant layout options inside a single interactive theme- and state-aware `prototype.html`, runs a two-pass critique, iterates with the user, and locks the winning `ui_spec.md` + pruned `prototype.html` in `docs/designs/YYYY-MM-DD_<name>/`.

## 3. Planning

Convert a finalized proposal (and optional UI design bundle) into a lean, actionable implementation plan.

* **Trigger**: "Plan feature X / Implement proposal Y."
* **Agent Skill Used**: `sdd-plan`
* **Action**: The agent consults `docs/README.md` to load only relevant `specs/`/`adrs/`, reads the proposal from `docs/proposals/` (plus `docs/designs/<plan_stem>/ui_spec.md` + `prototype.html` if present), and writes contracts/signatures/invariants (~100–180 lines) plus a vertically sliced checklist (BE+tests, FE+tests, DB migration safety if touching persistence models) into `docs/plans/active_plan.md`.

## 4. Execution & Implementation

Execute the plan with vertical phasing, two-speed verification gates, and task checkbox tracking.

* **Trigger**: "Implement the active plan."
* **Agent Skill Used**: `sdd-implement`
* **Action**: The agent implements and tests Phase 1 (Backend) before Phase 2 (Frontend), iterates with targeted inner-loop tests per task, runs the full verification pipelines declared in each touched `<repo>/AGENTS.md` (lint, format check, static type/boundary check, full test suite, and DB migration upgrade/downgrade safety checks when migrating) plus `DESIGN.md` visual verification for UI changes at phase boundaries, and marks `- [x]` in `docs/plans/active_plan.md`.

## 4b. Adversarial Diff Review *(Optional — On Demand)*

Catch subtle bugs, violated invariants, `DESIGN.md` regressions, or cross-stack contract drift in an isolated context before finalizing — especially useful for frontend diffs, high-risk backend changes (auth, permissions, concurrency, migrations, billing/quotas), or after multi-iteration Stage 2 fixes.

* **Trigger**: "Review the diff / Run `sdd-review`."
* **Agent Skill Used**: `sdd-review`
* **Action**: Inspects `git diff` against `docs/plans/active_plan.md` and relevant living `specs/`/`adrs/` in a fresh read-only context (delegating to a read-only subagent if run in the implementing session) and reports `Must Fix` / `Should Fix` findings without style nitpicks.

## 5. Finalization & Sync

Update the knowledge base to reflect the new system state, archive the plan, and record any permanent architecture decisions.

* **Trigger**: "The feature is complete, please finalize the plan."
* **Agent Skill Used**: `sdd-finalize`
* **Action**: The agent syncs living specs in `docs/specs/` (maintaining 4-field YAML frontmatter, workspace-relative backtick code paths, and ~250–300 line soft caps), appends a lean ADR to `docs/adrs/` *only* if all 3 ADR criteria hold, deletes the implemented proposal from `docs/proposals/` and any temporary bundle from `docs/designs/`, moves `active_plan.md` into `docs/archive/YYYY-MM/` (without listing it in `docs/README.md`), clears `## Active Work`, and runs `python3 docs/scripts/check_docs.py`.

## 6. Commit Execution

Stage and commit changes across affected repositories with search-optimized, agentic commit messages referencing the completed plan.

* **Trigger**: "Commit the changes / Run sdd-commit."
* **Agent Skill Used**: `sdd-commit`
* **Action**: The agent inspects `git status --short` across modified workspace repositories, crafts a concise commit message tagged with `Plan: <plan_name>` for each modified repo, and runs `git add` + `git commit` after confirming no stray files are present. Remote pushes remain manual.

## Fast Track — Bug Fixes & Small Tweaks

Handle targeted bug fixes and small localized UI/copy tweaks (~1–5 files) in one session without proposal or `active_plan.md` ceremony.

* **Trigger**: "Fix bug X / Run `sdd-fix`."
* **Agent Skill Used**: `sdd-fix`
* **Action**: Escalates to `sdd-propose` / `sdd-plan` if DB migrations, new endpoints, or new screens are needed; otherwise writes a failing regression test first (when testable), applies the minimal root-cause fix, runs the full verification suites declared in each touched `<repo>/AGENTS.md`, updates affected `docs/specs/*.md` inline *only if* an invariant/contract changed (plus `python3 docs/scripts/check_docs.py`), and hands off to optional `sdd-review` / `sdd-commit` without a `Plan:` footer.

## Periodic Maintenance — Drift & Hygiene Audit

Periodically (or after ad-hoc changes bypassing SDD), verify that living specs and `AGENTS.md` files match the actual codebase.

* **Trigger**: "Audit the docs / Check docs for drift."
* **Agent Skill Used**: `sdd-audit`
* **Action**: Runs `python3 docs/scripts/check_docs.py` for deterministic link/path/sync validation, then compares `docs/specs/*.md` and `AGENTS.md` files against actual codebase directories to produce a prioritized Drift Report.
