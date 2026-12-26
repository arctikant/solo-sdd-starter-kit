---
name: sdd-audit
description: >-
  Use this skill periodically (or after ad-hoc changes) to check docs/specs/, docs/README.md, and AGENTS.md files for broken links, stale code paths, or semantic drift against the codebase.
---

# SDD Audit Skill (Docs Hygiene & Semantic Drift)

Use this skill to keep the SDD knowledge base aligned with the live codebase without scanning historical `docs/archive/`.

## Procedure

1. **Run Deterministic Hygiene Check**:
   * Execute `python3 docs/scripts/check_docs.py` from the workspace root *(or `python3 scripts/check_docs.py --ws-root <path>` when needed)*.
   * Record every reported error and soft warning (e.g., broken links, missing `code_paths`, `README.md` router drift, `file://` URIs, specs exceeding the 300-line soft cap).

2. **Semantic Spec Drift Audit (`docs/specs/*.md` vs. Code)**:
   * For each living spec (skipping `template.md`, or scoping to a user-specified domain subset), inspect the directories/files listed in its YAML frontmatter `code_paths`:
     * **Routes, Schemas & Errors**: Compare documented endpoints, request/response fields, and error codes/keys against actual route, schema, and service files.
     * **Models, Enums & State Machines**: Verify table/collection names, key constraints, enum values, and transitions still match the persistence and domain code.
     * **UI Guidelines (`docs/specs/ui_design_guidelines.md`, when present)**: Verify the **UI Component Inventory** matches actual shared UI primitives and layout shells.
     * **Spec Bloat (> 300 lines)**: For any spec triggering the soft line-cap warning, identify copy-pasted implementation code or superseded prose that can be condensed into contracts/invariants or split cleanly.
   * Do **not** read `docs/archive/` or `docs/notes/` during this audit.

3. **Agent Context Audit (`AGENTS.md` Hierarchy)**:
   * Check `docs/AGENTS.md` and every sibling `<repo>/AGENTS.md` against actual top-level modules, frontend directories, state stores, API clients, helpers/hooks, and verification commands in each repository's manifest/config files.

4. **Report & Confirm**:
   * Present a concise **Drift Report** grouped by severity:
     * **Errors (`check_docs.py` failures)** — broken paths, invalid links, missing metadata.
     * **Semantic Drift (Specs vs. Code)** — outdated endpoints, symbols, enums, or missing components.
     * **Context Drift (`AGENTS.md` / Router Table)** — missing or renamed modules, stores, services, or commands.
     * **Bloat Warnings (> 300 lines)** — suggested condensations or splits.
   * Ask the user to confirm before editing files (unless they explicitly asked to apply fixes directly).
