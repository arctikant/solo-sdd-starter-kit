<!-- NOTE: This file is designed to be symlinked to the parent directory of the multi-repo workspace (`AGENTS.md -> docs/AGENTS.md`). Relative paths within this file assume it is being read from that root directory. -->
# Workspace: Global Agent Instructions

This is a multi-repository workspace consisting of `frontend/`, `backend/`, and a shared knowledge base in `docs/` *(adapt directory names if you have additional services or use a single monorepo with a `docs/` folder)*.

> **CRITICAL INSTRUCTION**: This workspace uses a hierarchical context structure. Always read the relevant component's `AGENTS.md` before modifying code in that component:
> * `frontend/` — Frontend application and UI layer. **Read `frontend/AGENTS.md`** (and `DESIGN.md` for UI/visual work).
> * `backend/` — Backend API, domain logic, and persistence layer. **Read `backend/AGENTS.md`**.
> * `docs/` — Shared SDD Knowledge Base. **Start at `docs/README.md`**.

Each component's `<repo>/AGENTS.md` is the authoritative source for its stack conventions, architecture boundaries, central wiring checklists, and inner-loop + full-gate verification commands.

---

## Documentation Architecture & 3-Tier Progressive Disclosure

Follow this 3-tier strategy so context stays lean and accurate as the project grows:

1. **Tier 0 — Router (`docs/README.md`)**:
   * Always consult `docs/README.md` first. Its Router Table maps every domain and code path to the exact living spec(s) and ADR(s), plus any active `proposals/`, `designs/`, or `plans/active_plan.md`.
2. **Tier 1 — Task-Scoped Truth (`docs/specs/*.md`, `docs/adrs/*.md`)**:
   * Read **only** the 1–2 `specs/` and `adrs/` relevant to the domain you are modifying, then verify exact symbols in code.
   * When editing or creating specs: keep the 4-field YAML frontmatter (`domain`, `status`, `code_paths`, `adrs` with quoted 4-digit ADR IDs), prefer contracts/invariants over large code snippets, and aim for a ~250–300 line soft cap.
3. **Tier 2 — Cold Forensics (`docs/archive/YYYY-MM/`, `docs/notes/`) — Pull Only**:
   * **Do not** scan or read `docs/archive/` or `docs/notes/` for normal feature or bug-fix work; `docs/.ignore` excludes both from default `rg` and `fd` searches.
   * Look up an archived plan **only** when the user explicitly requests historical context or when tracing a `Plan: <plan_stem>` git commit footer — resolve deterministically to `docs/archive/YYYY-MM/<plan_stem>.md` (or use `rg --no-ignore` when searching history intentionally).

## Portable Link & Path Conventions (`docs/`)

* **Code paths**: Write plain workspace-relative backtick paths (e.g., `` `backend/app/...` `` or `` `frontend/src/...` ``). **Never** embed machine-specific `file://` URIs in active docs, proposals, plans, or skills.
* **Intra-`docs/` links**: Use standard relative Markdown links (e.g., `./ui_design_guidelines.md`, `../adrs/0001-example-decision.md`) so links work cleanly across GitHub, IDEs, and optional Markdown tools.
* **Hygiene Check**: Whenever modifying files under `docs/`, run `python3 docs/scripts/check_docs.py` (or `python3 scripts/check_docs.py` when run standalone) and resolve any reported errors.

## General Guidelines

* Do not perform `git add`, `git commit`, `git push`, or `git pull` unless explicitly requested by the user (e.g., via the `sdd-commit` skill).
* Always maintain consistency across the stack. If a feature spans both `frontend/` and `backend/`, inspect both sides of the API contract before writing code.
* Keep tests solid, but lean. Cover critical invariants, permissions, edge cases, and error paths.
