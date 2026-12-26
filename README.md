# SDD Knowledge Base

Central Spec-Driven Development (SDD) knowledge base covering architecture, specifications, decisions, and agent workflows across your application repositories. Inspired by best-in-class agent skills and modern agentic SDLC practices across the open-source community, adapted for lean solo development.

* **SDD Process**: [SDD Lifecycle Workflow (`WORKFLOW.md`)](./WORKFLOW.md)
* **Bootstrap Status**: *Template (Unconfigured — includes worked `example_*` spec & ADR)* — run `python3 docs/scripts/bootstrap.py` from your workspace root, then invoke `sdd-init` in your AI agent

---

## Active Work

* **`proposals/`**: *(None)*
* **`plans/active_plan.md`**: *(None)*

---

## Living Specifications (`specs/`)

Router table for **Tier 1** task-scoped reading. Each spec tracks *current* architecture and invariants, with canonical `code_paths` in its YAML frontmatter. Create new domain specs by copying [`specs/template.md`](./specs/template.md).

| Spec | Domain | Read when touching... | ADRs |
| :--- | :--- | :--- | :--- |
| [Plan Entitlements & Usage Quotas *(Example)*](./specs/example_usage_quotas.md) | `billing` | `backend/app/billing/`, `frontend/src/features/billing/` | [0001](./adrs/0001-example-usage-counters-and-soft-locks.md) |

---

## Architecture Decision Records (`adrs/`)

Immutable, append-only logs capturing permanent trade-offs and *why* a design was chosen. Create an ADR from [`adrs/template.md`](./adrs/template.md) only when all 3 ADR criteria hold.

| ADR | Decision | Domain |
| :--- | :--- | :--- |
| [0001 *(Example)*](./adrs/0001-example-usage-counters-and-soft-locks.md) | Period-Keyed Usage Counters & Non-Destructive Downgrade Soft-Locks | `billing` |

---

## Directory Map & Naming Conventions

| Directory | Format | Purpose & Agent Policy |
| :--- | :--- | :--- |
| `specs/` | `<domain_name>.md` | **Living system state** (4-field YAML frontmatter, ~250–300 line soft cap; `template.md` ignored by checks) |
| `adrs/` | `NNNN-<name>.md` | **Immutable decision log** (created via `adrs/template.md` only when all 3 ADR criteria hold) |
| `proposals/` | `YYYY-MM-DD_<name>.md` | **Active RFCs** for unimplemented features (deleted on `sdd-finalize`; listed in `Active Work`) |
| `plans/` | `active_plan.md` | **Single active execution plan** (archived to `archive/YYYY-MM/` on `sdd-finalize`) |
| `archive/` | `YYYY-MM/YYYY-MM-DD_<name>.md` | **Cold forensics only** — excluded from default `rg`/`fd` via `.ignore` and **never** listed here. Look up deterministically from git `Plan:` footers (`docs/archive/YYYY-MM/<stem>.md`) |
| `notes/` | Freeform `.md` | **Personal developer scratchpad** — excluded via `.ignore` unless explicitly requested |
| `scripts/` | `bootstrap.py`, `check_docs.py` | **Workspace symlink linker** (`bootstrap.py`; kept for multi-repo clones, removed in single-monorepos by `sdd-init`) & **deterministic docs hygiene check** (`check_docs.py`) |
| `templates/ui/` | Staged bundle | **Optional UI Design System bundle** (`DESIGN.md`, `ui_design_guidelines.md`, `sdd-design-ui`, `designs/`; installed or removed by `sdd-init`) |
| `.agents/skills/` | `sdd-<name>/SKILL.md` | **Portable SDD agent skills** symlinked to workspace root (`.agents -> docs/.agents`) |

---

## Local Setup & Workspace Structure

### 1. Quick Start (2 Steps)

Clone your code repositories (Full-Stack `backend/` + `frontend/`, Backend-only `backend/`, Frontend-only `frontend/`, or place this repo at `docs/` inside a single monorepo) side-by-side with this knowledge base as `docs/`:

```bash
mkdir my-app && cd my-app
git clone <backend-repo-url> backend    # optional for frontend-only
git clone <frontend-repo-url> frontend  # optional for backend-only
git clone <this-repo-url> docs

# Step 1: Create universal root symlinks (AGENTS.md, .agents)
python3 docs/scripts/bootstrap.py
```

*(Single monorepo tracked by one root `.git`? After cloning into `docs/`, remove the nested `docs/.git` folder — unless intentionally using a git submodule — before running `bootstrap.py` and `sdd-init` so the root repository tracks `docs/` files directly.)*

**Step 2**: Start your AI coding agent in the parent workspace root (`my-app/`) and prompt:

```text
Run sdd-init
```

`sdd-init` inspects your workspace, confirms project profile and optional UI Design Layer (`templates/ui/`), optionally drafts or patches `<repo>/AGENTS.md` and `DESIGN.md`, tailors `README.md` / `AGENTS.md` / `WORKFLOW.md`, removes one-time bootstrap scaffolding (`templates/`, worked `example_*` spec/ADR, `.agents/skills/sdd-init/`, and `scripts/bootstrap.py` in single-monorepos), and validates everything with `check_docs.py`.

*(Manual fallback without `sdd-init`: run `python3 docs/scripts/bootstrap.py --clean-examples` to create symlinks, remove the showcase `example_*` spec/ADR, and reset the `README.md` router tables — or run `ln -s docs/AGENTS.md AGENTS.md && ln -s docs/.agents .agents` in the workspace root before invoking `sdd-init`.)*

### 2. Component `<repo>/AGENTS.md` Contract

Because the SDD skills are stack-agnostic, each code repository owns its own `<repo>/AGENTS.md` describing:
* Module layout, architecture boundaries, and central wiring checklists.
* **Inner-loop** (single targeted test) and **full-gate** (lint, format check, static type / boundary check, full test suite, and DB migration safety check if applicable) commands.
* Domain-specific review hazards or UI framework rules (e.g., icon library, state management, i18n checks).

### 3. Editor & Markdown Tooling

All knowledge-base documents use standard plain Markdown and portable relative links — they work out of the box on GitHub, in any IDE, or in optional Markdown apps like Obsidian (`.obsidian/` is pre-ignored in `.gitignore`).

### 4. Hygiene Check

Run the zero-dependency checker after editing docs:

```bash
# From the parent workspace root (validates sibling code_paths too)
python3 docs/scripts/check_docs.py

# Standalone (skips cross-repo code_paths existence checks)
python3 scripts/check_docs.py

# Explicit workspace root / component prefixes / CI docs-only mode
python3 scripts/check_docs.py --ws-root /path/to/workspace --code-roots backend frontend
python3 scripts/check_docs.py --skip-code-paths
```
