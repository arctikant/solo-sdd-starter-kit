# 0001: Period-Keyed Usage Counters & Non-Destructive Downgrade Soft-Locks

> [!NOTE]
> **Worked Example** — Demonstrates target ADR density (~20 lines capturing a permanent trade-off passing all 3 ADR criteria in [`adrs/template.md`](./template.md)) for [`specs/example_usage_quotas.md`](../specs/example_usage_quotas.md). Removed automatically by `sdd-init` or `python3 docs/scripts/bootstrap.py --clean-examples`.

Track metered monthly actions in a dedicated `billing_usage_counters` table keyed by `(workspace_id, metric, period_ym)` via atomic `UPSERT` increments, and transition excess resources to a read-only `LOCKED` state on plan downgrade rather than deleting user data or running monthly reset cron jobs.

## Considered Options

* **Live `COUNT(*)` over event logs + midnight cron resets**: Rejected because range scans degrade on hot write paths, and cron batch resets introduce timezone boundary drifts and partial-failure states.
* **Hard-deleting excess data or blocking workspace access on downgrade**: Rejected because destructive downgrades cause severe churn and support tickets, while full lockouts block users from reaching billing settings.
* **UTC `'YYYY-MM'` counter rows + explicit `ACTIVE | LOCKED` resource state machine**: Chosen for O(1) indexed quota checks, zero-cron month rollovers, and instant reversible re-activation on upgrade.

## Consequences

* Every metered write path must increment its counter inside the **same database transaction** as the domain mutation so failed or rolled-back operations consume `0` quota.
* Read queries remain open for `LOCKED` items, while write guards evaluate `ACTIVE` lock status (`403 billing.resource_locked`) *before* monthly quota (`403 billing.quota_exceeded`).
* Deleting an `ACTIVE` resource or upgrading plans triggers deterministic lock reconciliation (`reconcile_project_locks`), promoting the oldest `LOCKED` items back to `ACTIVE` up to the current tier cap.
