---
name: sdd-propose
description: >-
  Use this skill when the user has an idea for a new feature, wants to explore or clarify requirements, or asks to create a proposal. It interviews the user, investigates relevant codebase context, and generates a structured proposal in the docs repository.
---

# SDD Propose Skill (Design Tree & Grilling)

When the user wants to brainstorm, explore a new feature, or capture requirements, use the **Design Tree & Frontier** discovery methodology to systematically eliminate ambiguities and produce a comprehensive proposal.

## Discovery Procedure

### 1. Fact-Finding (Agent's Job)
* **Never ask the user for facts you can look up yourself.**
* Consult the `docs/README.md` Router Table first and read only the relevant living `docs/specs/*.md`, `docs/adrs/*.md`, and any overlapping active `docs/proposals/` (skip `docs/archive/` and `docs/notes/`).
* Search the workspace code repositories to inspect existing models, database schemas, API routes, state stores, API clients, and UI components related to the feature before formulating questions.

### 2. Map the Design Tree & Work the Frontier in Rounds
* Conceptualize the feature as a **design tree** where high-level choices branch into downstream decisions.
* The **frontier** consists of all decisions whose prerequisites are already settled.
* Ask the entire frontier in structured rounds using your interactive question tool if available (e.g., `ask_question` / `AskUserQuestion`), or formatted round blocks, always providing your **recommended answer** for each question:

```text
❓ **Q1** - **<question title>**: <question body with options>
➡️ <your recommended answer and rationale>
```

### 3. Recompute Frontier
* Each round of user answers reshapes the tree and unblocks downstream questions for the next round.
* Repeat until the frontier is **empty** (every branch visited, nothing silently assumed).

### 4. Generate the Proposal
Once all decision branches are resolved, generate `docs/proposals/YYYY-MM-DD_<feature_name>.md`:
* `# Proposal: [Title]`
* `## 1. Problem & Context` (The "Why" — user motivation, business value)
* `## 2. User Experience & UI Behavior` (The "What" — capturing all settled tree decisions and UI flows)
* `## 3. Proposed Technical Architecture` (Schemas, models, services, endpoints, state machines)
* `## 4. Scope & Dependencies` (In-scope vs. explicit out-of-scope, prerequisites)
* **Portable Link Hygiene**: Reference code paths using workspace-relative backticks (e.g., `` `backend/...` ``, `` `frontend/...` ``) and intra-`docs/` links using relative Markdown paths (`../specs/...`). Never embed machine-specific `file://` URIs.

### 5. Link & Handoff
* Add the proposal link under `## Active Work` in `docs/README.md`.
* Inform the user that the proposal is locked and suggest the next step based on scope:
  * **Full UI Flow** (when `sdd-design-ui` is installed — UI-heavy features, new screens, or complex interactions): Suggest invoking `sdd-design-ui` next to explore layout options and lock an interactive prototype + component mapping before planning.
  * **Simplified Flow** (backend changes, refactors, or minor UI updates): Suggest proceeding directly to `sdd-plan`.
