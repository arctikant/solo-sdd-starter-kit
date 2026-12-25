# SDD Knowledge Base

Central Spec-Driven Development (SDD) knowledge base covering architecture, specifications, decisions, and agent workflows across your application repositories.

* **Visual Design System**: [Application Design System (`DESIGN.md`)](./DESIGN.md) *(template; symlinked at workspace root as `DESIGN.md` for UI projects)*
* **SDD Process**: [SDD Lifecycle Workflow (`WORKFLOW.md`)](./WORKFLOW.md)

---

## Active Work

* **`proposals/`**: *(None)*
* **`designs/`**: *(None)*
* **`plans/active_plan.md`**: *(None)*

---

## Living Specifications (`specs/`)

Router table for **Tier 1** task-scoped reading. Each spec tracks *current* architecture and invariants, with canonical `code_paths` in its YAML frontmatter. Create new domain specs by copying [`specs/template.md`](./specs/template.md).

| Spec | Domain | Read when touching... | ADRs |
| :--- | :--- | :--- | :--- |
| [UI Design System & Components](./specs/ui_design_guidelines.md) | `ui` | `frontend/src/` | — |

---

## Architecture Decision Records (`adrs/`)

Immutable, append-only logs capturing permanent trade-offs and *why* a design was chosen. Create an ADR from [`adrs/template.md`](./adrs/template.md) only when all 3 ADR criteria hold.

| ADR | Decision | Domain |
| :--- | :--- | :--- |
| *(None yet)* | — | — |

---

## Directory Map & Naming Conventions

| Directory | Format | Purpose & Agent Policy |
| :--- | :--- | :--- |
| `specs/` | `<domain_name>.md` | **Living system state** (4-field YAML frontmatter, ~250–300 line soft cap; `template.md` ignored by checks) |
| `adrs/` | `NNNN-<name>.md` | **Immutable decision log** (created via `adrs/template.md` only when all 3 ADR criteria hold) |
| `proposals/` | `YYYY-MM-DD_<name>.md` | **Active RFCs** for unimplemented features (deleted on `sdd-finalize`; listed in `Active Work`) |
| `designs/` | `YYYY-MM-DD_<name>/` | **Temporary UI design bundles** (`ui_spec.md` + `prototype.html`; deleted on `sdd-finalize`) |
| `plans/` | `active_plan.md` | **Single active execution plan** (archived to `archive/YYYY-MM/` on `sdd-finalize`) |
| `archive/` | `YYYY-MM/YYYY-MM-DD_<name>.md` | **Cold forensics only** — excluded from default `rg`/`fd` via `.ignore` and **never** listed here. Look up deterministically from git `Plan:` footers (`docs/archive/YYYY-MM/<stem>.md`) |
| `notes/` | Freeform `.md` | **Personal developer scratchpad** — excluded via `.ignore` unless explicitly requested |
| `scripts/` | `check_docs.py` | **Deterministic docs hygiene check** (`python3 docs/scripts/check_docs.py`) |
| `.agents/skills/` | `sdd-<name>/SKILL.md` | **Portable SDD agent skills** symlinked to workspace root (`.agents -> docs/.agents`) |

---

## Local Setup & Workspace Structure

### 1. Multi-Repo ("Virtual Monorepo") Setup

Clone your code repositories and this knowledge base side-by-side into a single parent directory:

```bash
mkdir my-app && cd my-app
git clone <frontend-repo-url> frontend
git clone <backend-repo-url> backend
git clone <this-repo-url> docs

# In the parent directory, create symlinks for AI agents
ln -s docs/AGENTS.md AGENTS.md
ln -s docs/DESIGN.md DESIGN.md
ln -s docs/.agents .agents
```

Start your AI coding agent from the parent directory (`my-app/`) so it sees `AGENTS.md`, `DESIGN.md`, `.agents/`, `frontend/`, `backend/`, and `docs/` together.

*(Using a single monorepo instead? Place this folder at `docs/` in the repo root and create the same three symlinks.)*

*(Backend-only, CLI, or docs-only project without a UI? Omit the `DESIGN.md` symlink, delete `DESIGN.md` and `specs/ui_design_guidelines.md`, and remove their two links from the top of this `README.md`.)*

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
