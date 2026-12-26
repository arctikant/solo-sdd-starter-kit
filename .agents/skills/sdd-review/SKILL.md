---
name: sdd-review
description: >-
  Use on demand after implementation (especially for frontend diffs, high-risk backend changes, migrations, concurrency, or multi-iteration fixes) to run a fresh-context, read-only adversarial code review against git diff, active_plan.md, and relevant living specs.
---

# SDD Review Skill (Fresh-Context Adversarial Diff Audit)

Optional on-demand review gate between `sdd-implement` and `sdd-finalize`. Designed to catch subtle defects, invariant violations, and cross-stack contract drift that manual testing or author bias can miss.

## When to Use

* **Frontend diffs**: Component lifecycle, reactive state, strict typing, `DESIGN.md` semantic tokens, `ui_design_guidelines.md`, and localization parity (if applicable).
* **High-risk backend changes**: Auth, permissions/locks, billing/quotas, domain state machines, DB migrations, caching/queue concurrency, or multi-repo API contract changes.
* **Multi-iteration Stage 2 work**: After several fix rounds where regressions or leftover scope drift can creep in.

## Core Guardrails

1. **Fresh-Context Isolation**:
   * If invoked in the same session that implemented the changes, **MUST** delegate the inspection to a fresh read-only subagent reading only `git diff`, `docs/plans/active_plan.md` (if present), relevant `<repo>/AGENTS.md` files, and the scoped `docs/specs/*.md` / `docs/adrs/*.md`.
   * If already invoked in a brand-new session, perform the read-only inspection directly.
2. **Read-Only First**: Do not edit code or stage git changes unless the user explicitly asks to "review and fix".
3. **Zero Nitpicks**: Report **only** concrete bugs, violated invariants, security/ownership/precedence holes, concurrency/lifecycle hazards, contract drift, `DESIGN.md` violations, or hollow tests. Every finding must cite `path:line`, a concrete failure scenario, and a crisp fix direction. If clean, state explicitly that no issues were found.

## Procedure

1. **Scope the Diff**:
   * Run `git status --short`, `git diff`, `git diff --cached`, and inspect new untracked files across modified repositories (or the user-specified repo/commit range).
   * Read `docs/plans/active_plan.md` (if present), touched `<repo>/AGENTS.md` files, and consult `docs/README.md` to load **only** the relevant `docs/specs/*.md` and `docs/adrs/*.md` (never scan `docs/archive/` or `docs/notes/`).

2. **Run High-Signal Audit** *(via fresh read-only subagent when in an implementing session)*:
   * **A. Plan/Spec Alignment & Scope**: Dropped requirements or edge cases, unintended out-of-scope modifications, dead/debug code.
   * **B. Backend, Persistence & Concurrency**:
     * Auth, ownership, and status/lock guards; verify check precedence (e.g., locks → quotas → rate limits).
     * Async/ORM hazards (lazy-load errors in async contexts, N+1 loops, transaction atomicity, stale server-defaulted timestamps after writes, deletion/detachment invariants).
     * Cache/queue partial-failure consistency, idempotency, and timeouts.
     * DB migration safety (working rollback/downgrade, nullable/default safety for existing rows, FK and query filter indexes).
     * Any component-specific rules declared in the backend's `AGENTS.md` (e.g., `backend/AGENTS.md`, or root `AGENTS.md` in a single-repo app).
   * **C. Frontend, Design System & State**:
     * Reactive state handling, listener/timer cleanup on unmount, stale-request race guards (e.g., `AbortController` / cancellation), double-submit / pending-state guards, portal/modal cleanup, and strict typing with zero unsafe escapes (`any`).
     * `DESIGN.md` & `docs/specs/ui_design_guidelines.md` *(when present)*: token purity (zero raw magic hexes bypassing declared tokens), contrast compliance across supported themes, geometry & elevation consistency, at most one primary CTA per surface, single declared icon pack, shared primitive reuse, complete view states, and narrow-viewport overflow safety.
     * Localization / i18n parity (when applicable): no hardcoded UI copy, matching keys/placeholders/plural slots across locales.
     * Any component-specific rules declared in the frontend's `AGENTS.md` (e.g., `frontend/AGENTS.md`, or root `AGENTS.md` in a single-repo app).
   * **D. Cross-Stack API Contracts**: Parity between backend schemas, status codes, structured error keys/codes, and exposed headers vs. frontend API client types and error mapping.
   * **E. Test Signal Quality**: Over-mocked or tautological assertions, or missing critical error/boundary branches (`401`/`403`, `422`, `429`, empty/concurrent states).

3. **Structured Output**:
   * Group findings into:
     * **Must Fix** *(bugs, security/auth holes, broken invariants, contract drift)*
     * **Should Fix** *(edge cases, lifecycle/design-system issues, weak test coverage)*
     * **Verified Clean** *(brief scope summary or explicit clean verdict)*

4. **Handoff**:
   * Ask the user which items to fix (or apply fixes directly if they asked to review and fix), and remind to re-run verification checks after any edits before running `sdd-finalize`.
