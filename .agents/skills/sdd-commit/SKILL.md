---
name: sdd-commit
description: >-
  Use this skill when the user asks to commit changes based on an active plan, a newly finalized plan from sdd-finalize, a specific plan from docs/archive/, or ad-hoc bug fixes. It crafts concise, agent-searchable commit messages (formatted with the plan reference footer when a plan is active, newly finalized, or specified, or omitting it when no plan applies) and executes git add and git commit for each modified repository.
---

# SDD Commit Skill

Use this skill to stage and commit changes across all modified git repositories in the workspace (e.g., `backend/`, `frontend/`, `docs/`, or any other sibling git repo) using high-signal, search-optimized commit messages.

> **SAFETY GUARDRAIL**: Only execute `git add` and `git commit` when this skill is explicitly invoked by the user. Never execute `git push`, `git pull`, or destructive git commands.

---

## Procedure

### 1. Identify the Plan
1. **User-specified plan**: If the user explicitly provides a plan name or file path (e.g., `2026-10-25_feature_name` or `docs/archive/2026-10/2026-10-25_feature_name.md`), resolve a bare stem `YYYY-MM-DD_<name>` deterministically to `docs/archive/YYYY-MM/YYYY-MM-DD_<name>.md`, load that plan, and extract its plan stem identifier.
2. **Active plan**: If no plan is specified by the user, check if `docs/plans/active_plan.md` exists. If it exists, read its `Plan Stem` header (or extract the stem from its title/proposal reference).
3. **Newly finalized archived plan**: If no plan was specified by the user AND `docs/plans/active_plan.md` does not exist, inspect `git status --porcelain` in `docs/` (or the repo root in a single-repo setup) for a newly added/untracked `archive/YYYY-MM/YYYY-MM-DD_<name>.md` (or `docs/archive/YYYY-MM/YYYY-MM-DD_<name>.md`) created by `sdd-finalize`. If **exact match count is 1** and the changes are not an unrelated `sdd-fix`, use its `<plan_stem>` (`YYYY-MM-DD_<name>`) for `Plan: <plan_stem>`. Still do **NOT** scan already-committed historical files in `docs/archive/`.
4. **No plan (`sdd-fix` / ad-hoc changes / bug fixes)**: If no plan was specified by the user, `docs/plans/active_plan.md` does not exist, AND there is no single newly archived uncommitted plan from `sdd-finalize` (or the changes come from `sdd-fix` / an unrelated bug fix), treat this as a change without an associated plan and do **NOT** include a `Plan: ...` footer line.

### 2. Pre-Stage Sanity Check
Discover each git repository in the workspace (the root itself if single-repo, or each immediate subdirectory containing `.git`) and run `git status --short` to identify modified repositories and confirm no accidental temporary, secret, or scratch files exist:
```bash
git -C <repo> status --short
```
Stop and ask the user if any unexpected or scratch files appear before staging.

### 3. Craft Agentic, Search-Optimized Commit Messages

Effective commit messages in agentic workflows must be **concise** yet dense with **retrieval tokens** (component names, endpoint URLs, schema fields, enum values) so future agents searching git history via `git log --grep` can locate related changes immediately.

#### Message Format Standards:
1. **Header Line**:
   - Conventional Commits format: `<type>(<scope>): <concise imperatively phrased summary>` (max 72 chars).
   - Types: `feat`, `fix`, `refactor`, `perf`, `test`, `docs`, `chore`.
   - Scope: Domain/module name (e.g., `auth`, `billing`, `search`, `ui`, `docs`).
2. **Body**:
   - 2 to 6 bullet points describing key architectural decisions, schema changes, and functional additions.
   - Include concrete symbol and route names.
3. **Footer**:
   - If a plan was identified in Step 1 (active, newly finalized, or user-specified):
     ```
     Plan: <plan_stem>
     ```
   - If no plan was identified in Step 1, **omit** the footer line completely.

### 4. Stage & Commit per Affected Repository

For each repository that has verified modified or untracked files, stage only the verified paths from Step 2 (never sweep in unreviewed files with `add -A`) and commit using a heredoc:

**With associated plan:**
```bash
git -C <repo> add -- <verified_paths...> && git -C <repo> commit -m "$(cat <<'EOF'
<type>(<scope>): <summary>

- <bullet 1>
- <bullet 2>

Plan: <plan_stem>
EOF
)"
```

**Without associated plan:**
```bash
git -C <repo> add -- <verified_paths...> && git -C <repo> commit -m "$(cat <<'EOF'
<type>(<scope>): <summary>

- <bullet 1>
- <bullet 2>
EOF
)"
```

### 5. Summary
Report the created commit hashes and subjects for each repository so the user can review and push at their convenience.
