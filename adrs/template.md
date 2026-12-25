# [NNNN]: [Short title of the decision]

[1-3 sentences: what is the context, what did we decide, and why.]

## Considered Options (Optional)
* [Option A]: [Why rejected]
* [Option B]: [Why chosen]

## Consequences (Optional)
* [Non-obvious downstream effects, trade-offs, or constraints]

---

## When to Write an ADR (Criteria Checklist)

Only create an ADR when **ALL THREE** of the following are true:

1. **Hard to reverse**: The cost of changing your mind later is meaningful (e.g. database choice, message bus, architectural shape).
2. **Surprising without context**: A future developer reading the code would wonder *"Why on earth did they do it this way?"*
3. **The result of a real trade-off**: There were genuine alternatives and you picked one for specific reasons.

*If any of the three is missing, skip the ADR.*

### What qualifies:
* **Architectural shape**: Monorepo layout, CQRS write/read splitting, event-driven communication.
* **Technology choices with lock-in**: Database engine, message broker, state management library.
* **Deliberate deviations from the obvious path**: Manual SQL on a hot path, denormalized projections, custom caching invariants.
* **Constraints not visible in code**: Compliance limits, strict latency bounds.
