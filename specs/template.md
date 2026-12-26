---
domain: <domain_name>
status: active
code_paths:
  - backend/<module_or_dir>/
  - frontend/<module_or_dir>/
adrs: []
---

<!-- Copy to specs/<domain_name>.md, fill the 4-field YAML frontmatter above using your workspace's configured component root prefixes (e.g., backend/..., frontend/..., src/...), quote 4-digit ADR IDs like ["0001"], and register it in docs/README.md. Keep focused on contracts, invariants, and state machines (~250-300 line soft cap). Never embed machine-specific file:// URIs. -->

# [Domain Name] Specification

## 1. Overview & Architectural Role

Briefly describe the domain's responsibility, boundaries, and key dependencies. Link related specs (`./other_domain.md`) and ADRs (`../adrs/0001-example-decision.md`).

## 2. Data Models, State Machines & Invariants

Document tables/collections, key constraints, enums, legal state transitions, and invariants that must never be violated. Keep snippets concise — point to exact files with workspace-relative backticks (e.g., `` `backend/path/to/model` ``).

## 3. Service & API Contracts

Document public endpoints, request/response shapes, error codes/keys, permission guards, rate limits, and idempotency/concurrency rules.

## 4. Frontend / Cross-Stack Integration & Edge Cases

Document client state ownership, UI guards, caching/invalidation behavior, and critical edge cases (`empty`, `error`, `locked`, `concurrent`).
