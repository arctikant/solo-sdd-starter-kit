---
domain: billing
status: active
code_paths:
  - backend/app/billing/
  - frontend/src/features/billing/
adrs: ["0001"]
---

# Plan Entitlements & Usage Quotas Specification

> [!NOTE]
> **Worked Example** — Illustrates target SDD spec density (~135 lines of contracts, state transitions, and invariants — no pasted implementation bodies). Compare with [`specs/template.md`](./template.md) and linked decision [`ADR 0001`](../adrs/0001-example-usage-counters-and-soft-locks.md). Removed automatically by `sdd-init` or `python3 docs/scripts/bootstrap.py --clean-examples`.

## 1. Overview & Architectural Role

The `billing` domain owns subscription tier entitlements, hard capacity caps, monthly metered usage tracking, and non-destructive resource lock reconciliation. Feature modules never read tier config tables directly or mutate `billing_usage_counters`; they call `QuotaService` (`backend/app/billing/services/quota.py`) at the service boundary before committing metered writes.

| Tier | `Max Active Projects` | `Seats` | `Monthly AI Runs` | `Downgrade Policy` |
| :--- | :---: | :---: | :---: | :--- |
| **Free** | `3` | `1` | `25` | Excess projects become `LOCKED` (read-only) |
| **Pro** | `25` | `5` | `1,000` | Excess projects become `LOCKED` (read-only) |
| **Team** | `100` | `25` | `5,000` | Excess projects become `LOCKED` (read-only) |

### Related Decisions

* [ADR 0001: Period-Keyed Usage Counters & Non-Destructive Downgrade Soft-Locks](../adrs/0001-example-usage-counters-and-soft-locks.md)

---

## 2. Data Models, State Machines & Invariants

Persistence models live in `backend/app/billing/models.py`; atomic counter writes live in `backend/app/billing/repositories/usage_counter.py`.

| Table / Field | Key Constraints | Purpose |
| :--- | :--- | :--- |
| `billing_subscriptions` | `workspace_id` (`PK`/`FK`, unique), `tier` (`free \| pro \| team`), `version` (`int`, optimistic lock) | Authoritative plan tier for a workspace; omitted from general workspace-update schemas. |
| `billing_usage_counters` | `UNIQUE (workspace_id, metric, period_ym)`, `used_count` (`int >= 0`) | Period-keyed monthly usage counters (`period_ym` formatted as UTC `'YYYY-MM'`). |
| `projects.status` | Enum `ACTIVE \| LOCKED \| ARCHIVED` (indexed with `workspace_id, created_at`) | Enforces non-destructive read-only downgrade soft-locks without deleting user data. |

### Project Lock State Machine

```mermaid
stateDiagram-v2
    [*] --> ACTIVE: Created under cap
    ACTIVE --> LOCKED: Downgrade over cap
    LOCKED --> ACTIVE: Upgrade or slot freed
    ACTIVE --> ARCHIVED: User archives
    LOCKED --> ARCHIVED: User archives
    ARCHIVED --> [*]
```

* `ACTIVE` projects allow reads, mutations, and metered runs (subject to monthly quota).
* `LOCKED` projects remain readable and exportable, but block mutations and new metered runs.
* `ARCHIVED` is terminal for quota accounting — archived projects never count toward `Max Active Projects`.

### Core Invariants

1. **Transactional Quota Consumption**: Metered increments use atomic `INSERT ... ON CONFLICT (workspace_id, metric, period_ym) DO UPDATE SET used_count = used_count + :amount` inside the **same database transaction** as the domain mutation (`backend/app/billing/services/quota.py`). Failed validation, upstream timeouts, or rolled-back writes consume `0` units.
2. **Zero-Cron UTC Month Rollover**: `period_ym` is computed in UTC (`'YYYY-MM'`). When a new UTC month begins, a missing row reads as `used = 0` — no midnight reset batch job is required or permitted.
3. **Strict Guard Precedence**: Every guarded endpoint and worker must evaluate checks in exact order so UI upgrade and lock flows never collide:
   1. Auth / Workspace Membership (`401` / `403`)
   2. Resource Lock (`403 billing.resource_locked`)
   3. Monthly / Capacity Quota (`403 billing.quota_exceeded`)
   4. Burst Rate Limit (`429 common.rate_limited`)
4. **Deterministic Lock Reconciliation**: `reconcile_project_locks(workspace_id)` orders non-archived projects by `(created_at ASC, id ASC)`, keeping the oldest `max_projects` projects `ACTIVE` and transitioning the remainder to `LOCKED`. It runs atomically on every tier change and after deleting or archiving an `ACTIVE` project.

---

## 3. Service & API Contracts

Public HTTP routes are registered under `/api/v1/billing` (`backend/app/billing/routes.py`).

### `GET /api/v1/billing/entitlements`

Returns the authenticated workspace's active tier, effective limits, current UTC month usage, and lock summary:

```json
{
  "tier": "pro",
  "limits": {
    "max_projects": 25,
    "max_seats": 5,
    "max_monthly_ai_runs": 1000
  },
  "usage": {
    "active_projects": 12,
    "seats": 3,
    "monthly_ai_runs": 240
  },
  "locked_project_count": 0,
  "period_resets_at": "2027-01-01T00:00:00Z"
}
```

### `PATCH /api/v1/billing/subscription`

Accepts `{ "tier": "free" | "pro" | "team", "expected_version": int }`.

* Validates `expected_version` against `billing_subscriptions.version` to reject stale concurrent plan switches.
* Updates `tier`, increments `version`, and invokes `reconcile_project_locks(workspace_id)` in a single transaction.
* Returns the refreshed `GET /api/v1/billing/entitlements` payload (`200 OK`).

### Structured Error Contract

Clients match on stable `error_key` identifiers rather than human-readable message strings:

| HTTP Status | `error_key` | `error_params` | When Raised & Expected Client Action |
| :---: | :--- | :--- | :--- |
| `403` | `billing.resource_locked` | `{ "resource": "project", "tier": "free" }` | Mutation or run targets a `LOCKED` project. Keep content readable; open upgrade prompt. |
| `403` | `billing.quota_exceeded` | `{ "metric": "monthly_ai_runs", "limit": 25, "tier": "free" }` | Tier cap reached before action executes. Show upgrade dialog with reset date or cap copy. |
| `409` | `billing.subscription_conflict` | `{ "current_version": 4 }` | `expected_version` mismatch during concurrent tier switch. Refetch entitlements and prompt retry. |
| `429` | `common.rate_limited` | `{ "retry_after_seconds": 30 }` | Burst limit hit after lock and quota checks pass. Respect `Retry-After` header; disable trigger temporarily. |

---

## 4. Frontend / Cross-Stack Integration & Edge Cases

Client state is owned by `frontend/src/features/billing/store.ts`, consuming typed endpoints in `frontend/src/features/billing/api.ts`. Upgrade prompts share `frontend/src/features/billing/components/UpgradeDialog.tsx`.

* **Optimistic vs. Authoritative State**: UI disables creation buttons proactively when local usage hits `100%`, but the backend remains authoritative. Any `403 billing.quota_exceeded` or `403 billing.resource_locked` response refreshes entitlements before displaying `UpgradeDialog`.
* **No Destructive Downgrade Copy**: Downgrade confirmation copy must state the exact count of projects that will transition to read-only `LOCKED` status and confirm zero data loss.

### UI States & Edge-Case Matrix

| State / Scenario | Trigger | Expected UI Behavior |
| :--- | :--- | :--- |
| **Normal (`< 80%`)** | Active usage safely within tier cap | Neutral capacity meter (`used / max`) and normal primary CTAs. |
| **Approaching Cap (`>= 80%`)** | Usage ratio `>= 0.8` and `< 1.0` | Warning meter accent with inline UTC reset date (`period_resets_at`); actions remain enabled. |
| **Quota Reached (`100%`)** | `used >= max` | Capacity meter in error state; primary create/run action opens `UpgradeDialog` instead of submitting. |
| **Locked Project (Read-Only)** | `project.status === 'LOCKED'` | Persistent read-only banner; content and export remain accessible; edit/run controls disabled with lock reason tooltip. |
| **Concurrent / Double-Submit** | Rapid clicks or two tabs mutating tier/usage | Submit controls lock while request is in flight. Backend `UPSERT` and `expected_version` prevent over-allocation or lost updates; `409` triggers an entitlements refresh toast. |
