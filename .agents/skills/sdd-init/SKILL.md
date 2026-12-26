---
name: sdd-init
description: >-
  Use this one-time skill to bootstrap a new Full-Stack, Backend-only, Frontend-only, or Monorepo SDD workspace after running scripts/bootstrap.py. Detects sibling code repos and tooling, confirms project profile and optional UI Design Layer installation, optionally drafts or patches <dir>/AGENTS.md and DESIGN.md, cleans up bootstrap scaffolding, and runs check_docs.py.
---

# SDD Init Skill (One-Time Workspace Bootstrap)

Run this skill **once** when setting up a new project from the SDD starter kit. It adapts `docs/`, installs or omits the optional UI Design Layer (`templates/ui/`), optionally enriches component `AGENTS.md` and design tokens, removes one-time bootstrap scaffolding, and verifies everything with `check_docs.py`.

---

## Phase 1 — Silent Workspace & Codebase Discovery

**Never ask the user for facts you can inspect on disk.** Before formulating any questions:

1. **Locate `docs/` and `<ws_root>`**:
   * Determine whether the agent was launched from `<ws_root>` (containing a `docs/` child directory) or directly inside a directory literally named `docs` (where `<ws_root>` is `..`). If neither holds (e.g., cloned standalone as `~/Projects/solo-sdd-starter-kit`), **stop immediately** and ask the user to move/rename it to `<ws_root>/docs/` first — never scan an arbitrary parent directory.
   * Detect topology: **Multi-Repo ("Virtual Monorepo")** (no `.git` at `<ws_root>`, separate `.git` inside sibling code directories and `docs/`) vs. **Single Monorepo** (`.git` at `<ws_root>`). Flag if **both** `<ws_root>/.git` and `docs/.git` exist without `<ws_root>/.gitmodules` (nested `.git` gitlink hazard).
   * Inspect `<ws_root>/AGENTS.md`, `<ws_root>/.agents`, and `<ws_root>/DESIGN.md`: distinguish valid relative symlinks into `docs/` vs. missing paths vs. pre-existing non-symlink files or real directories (e.g., an existing root `AGENTS.md` or `.agents/` folder containing custom skills/rules).
2. **Scan manifests & code directories**:
   * Read top-level manifests at **both `<ws_root>/`** (for single-package monorepos or workspace root configs such as `package.json`, `pnpm-workspace.yaml`, `pyproject.toml`, `go.mod`, `Cargo.toml`, `Makefile`, `docker-compose.yaml`, `tsconfig.json`) **and** non-hidden code directories under `<ws_root>` (including nested workspace packages like `apps/*` or `packages/*`, excluding `docs/`, `node_modules/`, `.venv/`, `venv/`, `__pycache__/`, `dist/`, `build/`, `coverage/`, `target/`, `out/`, `vendor/`).
   * Infer each root's role (backend/API, frontend/UI, worker/CLI, shared package, mobile, desktop, extension), language, framework, test runner, linter/formatter, type-checker, and DB migration tool.
   * Distinguish **multi-component workspaces** (e.g., `backend/` + `frontend/`, `apps/api` + `apps/web` — where each component gets `<dir>/AGENTS.md` with a depth-accurate relative pointer to `<ws_root>/AGENTS.md` and `<ws_root>/docs/README.md`, e.g., `../AGENTS.md` or `../../AGENTS.md`) vs. **single-package monorepos** (manifest at `<ws_root>/` with code in `src/` or `app/` + `tests/` — where stack conventions and verification commands belong directly in `docs/AGENTS.md` rather than an artificial `src/AGENTS.md`).
   * For each multi-component code directory, check whether `<dir>/AGENTS.md` already exists, and if so, whether it already contains:
     * A depth-accurate SDD workspace pointer to `<ws_root>/AGENTS.md` and `<ws_root>/docs/README.md`.
     * Explicit **Inner-Loop** (single targeted test) and **Full-Gate** (lint, format, typecheck, full tests, migrations if applicable) verification commands.
   * Note that any starter `docs/specs/example_*.md` and `docs/adrs/*-example-*.md` files are worked showcase examples to be removed in Phase 5 — do **not** treat their sample `billing` paths as real project domains.
3. **Inspect UI / styling surfaces** *(when any frontend, web, mobile, or client directory exists)*:
   * Locate styling/token entry points (CSS custom properties, Tailwind `@theme` / config, theme store, font declarations), declared icon library, and shared UI primitive / layout directories (`components/ui/`, `layouts/`, etc.).

---

## Phase 2 — Flexible Interactive Configuration Round

Present a concise **Detected Workspace Summary** (3–5 bullets: topology, detected roots & stacks, existing `<dir>/AGENTS.md` status, detected UI token/component paths), then run **one structured confirmation round**.

Use your interactive question tool if available; if unavailable or suppressed, output **plain Markdown numbered options** so the user can reply compactly (e.g., `1A, 2A, 3A, 4A`). Always include a clear recommended default for each item:

1. **Project Name, Topology & Active Code Roots**:
   * Confirm the project title, topology (**Multi-Repo** vs. **Single Monorepo**), and which code directories belong in this workspace — supporting:
     * **Full-Stack** (e.g., `backend/` + `frontend/`),
     * **Backend / Non-UI** (e.g., `backend/` API, CLI, or worker),
     * **Frontend-Only** (e.g., `frontend/` SPA, mobile, desktop, or browser extension), or
     * **Custom / Single-Monorepo roots** (nested packages like `apps/*` / `packages/*`, single-package root `src/`, or planned greenfield directories not created yet).
   * *(Ask **only** if both `<ws_root>/.git` and `docs/.git` exist without `<ws_root>/.gitmodules`)*:
     * **(A — Recommended for Single Monorepo)** Remove nested `docs/.git` so the root repository tracks `docs/` files directly instead of recording an unregistered gitlink.
     * **(B)** Keep `docs/` as a separate git repository.
2. **UI Design Layer (`with_ui: yes | no`)**:
   * Default recommendation: **`yes`** if any frontend/client root is present, **`no`** for backend/CLI/worker-only *(user may override either way — e.g., `yes` for SSR/HTMX backends)*.
   * State clearly: **`yes`** installs `docs/DESIGN.md` (+ root `DESIGN.md -> docs/DESIGN.md` symlink), `docs/specs/ui_design_guidelines.md`, `docs/designs/`, and `.agents/skills/sdd-design-ui/`. **`no`** omits all UI files, skills, and links.
3. **`AGENTS.md` & Pre-Existing Root File Strategy**:
   * **For multi-component code directories** *(ask for each existing component directory)*:
     * **If `<dir>/AGENTS.md` is missing**:
       * **(A — Recommended)** Draft `<dir>/AGENTS.md` from inspected code & manifests (module layout, architecture boundaries & central wiring checklist, Inner-Loop single-test command, Full-Gate verification pipeline, review hazards, and depth-accurate pointer to `<ws_root>/AGENTS.md` and `<ws_root>/docs/README.md`).
       * **(B)** Skip for now.
     * **If `<dir>/AGENTS.md` already exists** *(never overwrite blindly)*:
       * **(A)** Keep as-is (Skip) — *recommend when SDD pointer and verification commands are already clear*.
       * **(B)** Minimal non-destructive patch — *recommend when missing the 2-line depth-accurate SDD pointer (e.g., `../AGENTS.md` / `../docs/README.md` or `../../AGENTS.md` / `../../docs/README.md`) or explicit Inner-Loop / Full-Gate commands; preserves 100% of existing rules*.
       * **(C)** Audit & refresh against live code (review proposed edits before saving).
   * **For single-package monorepos** *(manifest at `<ws_root>/` with code in `src/` or `app/`)*:
     * **(A — Recommended)** Embed stack conventions, architecture boundaries, and Inner-Loop + Full-Gate verification commands directly into `docs/AGENTS.md` (symlinked at `<ws_root>/AGENTS.md`) instead of creating `src/AGENTS.md`.
     * **(B)** Skip stack details for now.
   * *(Ask **only** if `<ws_root>/AGENTS.md`, `<ws_root>/DESIGN.md`, or `<ws_root>/.agents/` already exists as a non-symlink file or real directory)*:
     * **(A — Recommended)** Merge existing root instructions / custom `.agents/` skills into `docs/AGENTS.md` / `docs/DESIGN.md` / `docs/.agents/` and replace the root path with the relative symlink.
     * **(B)** Leave untouched.
4. **UI Design System Pre-Population** *(ask **only** when `with_ui = yes`)*:
   * **If existing frontend code was detected**:
     * **(A — Recommended)** Pre-populate `docs/DESIGN.md` and `docs/specs/ui_design_guidelines.md` from real project tokens, theme setup, icon library, and shared UI primitives (setting `status: active` with real `code_paths`).
     * **(B)** Install clean starter templates (`Template (Unconfigured)` / `status: draft`) to customize later.
   * **If greenfield (no frontend code yet)**:
     * **(A — Recommended)** Install clean starter templates (`Template (Unconfigured)` / `status: draft` so `check_docs.py` passes before frontend directories exist).
     * **(B)** Lock initial brand/theme/icon basics now via a quick 3-question follow-up (aesthetic/theme policy, primary accent & fonts, icon library).

**Wait for explicit user confirmation before writing, moving, or deleting any files.**

---

## Phase 3 — Nested Git Resolution, UI Bundle Installation & Root Symlinks

1. **Resolve nested `docs/.git` (Single Monorepo only)**:
   * Only if explicitly confirmed in Phase 2, delete `docs/.git` so the root repository tracks `docs/` files directly.
2. **Merge pre-existing root files or directories**:
   * Only if explicitly confirmed in Phase 2, merge existing non-symlink `<ws_root>/AGENTS.md`, `<ws_root>/DESIGN.md`, or real `<ws_root>/.agents/` contents/skills into `docs/` first, then remove the non-symlink root path so `bootstrap.py` can link cleanly.
3. **When `with_ui = yes`**:
   * **Copy/install** from `docs/templates/ui/` *(idempotent — copy rather than directory `mv` so an existing `docs/designs/` never nests `docs/designs/designs/`; Phase 5 deletes `docs/templates/`)*:
     * `docs/templates/ui/DESIGN.md` → `docs/DESIGN.md`
     * `docs/templates/ui/specs/ui_design_guidelines.md` → `docs/specs/ui_design_guidelines.md`
     * `docs/templates/ui/skills/sdd-design-ui/` → `docs/.agents/skills/sdd-design-ui/`
     * `docs/templates/ui/designs/` → `docs/designs/` (including `.gitkeep`)
   * Apply the user's Phase 2 UI choice:
     * **Pre-populated from real code** → fill tokens, typography, theme policy, icon library, and real `code_paths`; include **only verified existing** backticked component paths in the UI Component Inventory table (use non-backticked `*(none yet)*` or omit unbuilt primitives) and set `status: active` in `docs/specs/ui_design_guidelines.md` so `check_docs.py` passes cleanly.
     * **Starter template or greenfield** → update `code_paths` in `docs/specs/ui_design_guidelines.md` to match the confirmed or planned UI root (e.g., `frontend/src/`, `web/src/`, `apps/web/src/`, or `src/`) and keep `status: draft` until real component paths exist and are populated.
4. **When `with_ui = no`**:
   * Do **not** install `DESIGN.md`, `specs/ui_design_guidelines.md`, `sdd-design-ui`, or `designs/`.
   * If a broken `<ws_root>/DESIGN.md` symlink pointing to `docs/DESIGN.md` exists, remove that symlink.
5. **Ensure all root symlinks**:
   * When `docs/` is a direct child of `<ws_root>`, run `python3 docs/scripts/bootstrap.py` — it idempotently creates/verifies relative symlinks for `AGENTS.md`, `.agents`, and (when `docs/DESIGN.md` was installed) `DESIGN.md` (never force-overwrite non-symlink files without explicit confirmation).

---

## Phase 4 — Tailor Core Docs & Component `AGENTS.md` Files

Keep every link portable (workspace-relative backticks for code paths, relative Markdown links inside `docs/`, **never** `file://` URIs).

1. **`docs/README.md`**:
   * Set `# <Project Name> Knowledge Base` and update the intro paragraph to name the configured code roots (dropping the starter-kit "Inspired by..." sentence).
   * Remove the pre-init `Bootstrap Status` bullet.
   * **If `with_ui = yes`**: include the `Visual Design System` (`./DESIGN.md`) bullet, `designs/` under `## Active Work`, the `[UI Design System & Components](./specs/ui_design_guidelines.md)` row in `## Living Specifications` (matching its `Read when touching...` column to the configured `code_paths` in `docs/specs/ui_design_guidelines.md`), and the `designs/` row in `## Directory Map`.
   * **If `with_ui = no`**: omit all four UI entries above, and set the `## Living Specifications` table body to `| *(None yet — copy \`specs/template.md\`)* | — | — | — |`.
   * Remove worked-example rows (`./specs/example_*.md` from `## Living Specifications` and `./adrs/*-example-*.md` from `## Architecture Decision Records`, setting `## Architecture Decision Records` to `| *(None yet)* | — | — |` when no project ADRs exist).
   * Remove the `templates/ui/` row from `## Directory Map`, and remove pre-init `--clean-examples` showcase mentions when tailoring `## Local Setup & Workspace Structure`.
   * Tailor `scripts/` in `## Directory Map` and `## Local Setup & Workspace Structure` by topology:
     * **Multi-Repo**: keep `bootstrap.py` alongside `check_docs.py` and document `python3 docs/scripts/bootstrap.py` (plus exact `ln -s` fallback commands for `AGENTS.md`, `.agents`, and `DESIGN.md` if `with_ui = yes`) so future clones/worktrees can recreate root symlinks in one command.
     * **Single Monorepo**: list `check_docs.py` only under `scripts/`, and document that root symlinks (`AGENTS.md`, `.agents`, plus `DESIGN.md` if `with_ui = yes`) are tracked directly in git.
2. **`docs/AGENTS.md`**:
   * Update the topology intro and component bullet list to match only the active code roots (referencing `DESIGN.md` only when `with_ui = yes`). For single-package monorepos, embed stack conventions, architecture boundaries, and Inner-Loop + Full-Gate verification commands directly in `docs/AGENTS.md`.
   * Remove `designs/` from Tier 0 if `with_ui = no`, and adjust example backtick code paths and intra-`docs/` link examples so they match this workspace.
3. **`docs/WORKFLOW.md`**:
   * **If `with_ui = yes`**: keep `Simplified Flow`, `Full UI Flow` (`sdd-design-ui`), and `Fast / Bugfix Track` (adjust phase examples naturally for Frontend-only projects so plans do not assume a backend/DB phase).
   * **If `with_ui = no`**: streamline to `Standard Feature Flow` (`sdd-propose` → `sdd-plan` → `sdd-implement` → *(`sdd-review`)* → `sdd-finalize` → `sdd-commit`) and `Fast / Bugfix Track`, removing Section `2. UI Design Exploration` and `DESIGN.md` / `designs/` references.
4. **`docs/specs/template.md`**:
   * Align frontmatter `code_paths` examples to the configured roots (and adjust or drop Section 4 Frontend heading if strictly backend/non-UI).
5. **Component `<dir>/AGENTS.md` files**:
   * Apply each directory's confirmed Phase 2 action (draft new file, apply minimal non-destructive patch with depth-accurate relative pointers such as `../` or `../../` to `<ws_root>/AGENTS.md` and `<ws_root>/docs/README.md`, audit & refresh, or skip).

---

## Phase 5 — One-Time Self-Cleanup

Once Phases 3 and 4 are complete, remove one-time initialization scaffolding so the repository stays lean:

1. Delete `docs/templates/` recursively.
2. Delete worked showcase example files `docs/specs/example_*.md` and `docs/adrs/*-example-*.md` (if still present).
3. Delete `docs/.agents/skills/sdd-init/` recursively.
4. **If Single Monorepo**: delete `docs/scripts/bootstrap.py` *(keep `docs/scripts/bootstrap.py` in Multi-Repo workspaces as the repeatable workspace symlink linker; always keep `docs/scripts/check_docs.py`)*.

---

## Phase 6 — Verification Gate & Handoff

1. Run `python3 docs/scripts/check_docs.py` from `<ws_root>` *(or `python3 scripts/check_docs.py` when running standalone)* and resolve any errors or unexpected warnings until `Errors: 0`.
2. Verify root symlinks (`AGENTS.md`, `.agents`, and `DESIGN.md` when `with_ui = yes`) are relative symlinks resolving cleanly to existing targets inside `docs/`.
3. Report a concise summary:
   * Configured project name, topology, and code roots.
   * UI Design Layer status (`installed` + pre-populated/draft, or `omitted`).
   * `<dir>/AGENTS.md` (or `docs/AGENTS.md` for single-package monorepos) drafted, patched, or skipped.
   * One-time artifacts removed (`templates/`, worked `example_*` spec/ADR, `.agents/skills/sdd-init/`, plus `scripts/bootstrap.py` in single-monorepos).
   * `check_docs.py` output.
   * Remind the user to **start a fresh agent session in `<ws_root>`** (or reload skills/context) before feature work so the agent drops `sdd-init`, loads `sdd-design-ui` (if installed), and reloads the tailored `AGENTS.md`.
   * Remind the user they can invoke `sdd-commit` (without a `Plan:` footer) when ready to commit the initialized workspace docs.
