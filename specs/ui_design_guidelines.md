---
domain: ui
status: draft
code_paths:
  - frontend/src/
adrs: []
---

> **Setup Note**: Update `code_paths` to match your frontend directories, populate the UI Component Inventory below with your actual shared primitives, and flip `status: active` once connected. For backend-only, CLI, or docs-only projects without a UI, delete `DESIGN.md` and `specs/ui_design_guidelines.md` and remove their links from `README.md`.

# UI Design System & Component Guidelines

This document defines the shared component reuse rules and UI control contracts so screens remain consistent across the application.

> **Relationship to [`DESIGN.md`](../DESIGN.md)**: [`DESIGN.md`](../DESIGN.md) owns visual language (brand identity, theme policy, semantic tokens, typography, geometry/elevation, interaction states, and anti-patterns). This document owns the **UI Component Inventory**, shared primitive contracts, and the **Reuse → Extend → Localize → Create** decision ladder.

---

## Component Reuse & Decision Ladder

Follow this order whenever building or updating UI:

1. **Reuse as-is**: Use an existing shared primitive when it fits. Do not hand-roll raw HTML controls or duplicate modals, banners, tabs, pagination, tooltips, or toast notifications.
2. **Extend existing**: If a shared primitive covers ~80%+ of the need, extend it with a small, backward-compatible prop, variant, or slot instead of creating a parallel component.
3. **Keep domain-specific widgets local**: Composite widgets tied to a single feature live inside that feature's folder and compose shared primitives internally.
4. **Create a new shared primitive only when**:
   * No existing primitive can cleanly cover the case by extension, **and**
   * The control is domain-agnostic and reused in **2+ places** (or is a foundational design-system primitive).
   * Follow the contracts below, use tokens from `DESIGN.md`, include lean unit tests, and register the new primitive in the inventory table.

### UI Component Inventory

> **Discovery index only** — replace these starter rows with your project's actual workspace-relative file paths (e.g., `frontend/src/components/ui/...` or `src/components/ui/...`) and read source files directly for exact APIs.

| Role | Component Path | Use When | Key Notes |
| :--- | :--- | :--- | :--- |
| **Button** | *(fill in path)* | Standard actions, submits, cancels, and icon buttons | Variant, size, pending/disabled state |
| **Input** | *(fill in path)* | Single-line text, email, password, number, and search inputs | Label, error, helper hint, optional clear/adornments |
| **Textarea** | *(fill in path)* | Multi-line text input | Label, rows, error, helper hint |
| **Select / Combobox** | *(fill in path)* | Single- or multi-value option selection | Options, accessible label, error, keyboard nav |
| **Checkbox / Switch** | *(fill in path)* | Boolean selection and settings toggles | Accessible focus & disabled state |
| **Dialog / Modal** | *(fill in path)* | Confirmations and focused modal flows | Focus trap, `Escape` close, confirm/cancel ordering |
| **Banner / Alert** | *(fill in path)* | Inline page or section status, warning, or error callouts | Status role, optional action & dismiss controls |
| **Tabs** | *(fill in path)* | Horizontal view or section switching | Keyboard navigation & active indicator |
| **Pagination** | *(fill in path)* | Paginated list or table navigation | Hide or disable cleanly for single-page results |
| **Tooltip / Popover** | *(fill in path)* | Hover/focus hints and compact contextual menus | Avoid duplicate native `title` tooltips |
| **Toast / Notification** | *(fill in path)* | Global transient feedback notifications | Triggered via shared notification store/hook |
| **Authenticated / App Shell** | *(fill in path)* | Primary layout wrapping app routes | Shared nav, content max-width, responsive collapse |
| **Public / Auth Shell** | *(fill in path)* | Sign-in, registration, and public entry views | Focused layout consistent with `DESIGN.md` |

---

## Component Contract Anchors

Document your project's concrete conventions under each anchor below (keep snippets minimal and stack-accurate):

### 1. Action Hierarchy & Button Contracts
* **Variant Roles**: Define clear roles (e.g., `primary`, `secondary` / `outline`, `ghost` / `text`, `danger`, `danger-outline`).
* **Single Primary CTA**: At most one `primary` CTA per toolbar, card, modal, or form footer.
* **Action Ordering**: Pick one consistent convention for paired buttons (e.g., secondary/cancel on the left, primary/confirm on the right).
* **Double-Submit Protection**: Disable mutating buttons and show pending feedback while an async action is in flight.
* **Labels**: Keep text action buttons concise and verb-first; reserve icon-only buttons for controls with accessible labels/tooltips.

### 2. Form Controls & Validation States
* **Centralized Field Styling**: Share field style tokens or a base wrapper across `Input`, `Textarea`, `Select`, `Checkbox`, and `Switch` so controls feel uniform.
* **Mutually Exclusive States**: Model `Default`, `Hover`, `Focus`, `Error`, and `Disabled` via mutually exclusive state branches rather than stacking conflicting styles.
* **Labeling & Errors**: Explicitly pair every control with a label (or `aria-label`), render inline validation errors consistently, and keep helper text visually distinct from errors.
* *(Document exact error/hint placement, surface variants, or form library conventions here.)*

### 3. Overlays, Feedback & Layout Shells
* **Feedback Channel Rules**:
  * **Inline Banner / Alert**: Persistent contextual status, warnings, or recoverable load errors.
  * **Toast / Notification**: Transient confirmation or action failure feedback that does not require blocking flow.
  * **Dialog / Modal**: Destructive confirmations or focused sub-flows requiring user decision before continuing.
* **Overlay Lifecycle**: Trap focus when open, support `Escape` / explicit close behavior, restore focus on close, and clean up portals/listeners/scroll locks on unmount.
* **Layout Shells**: Route pages through the shared App Shell or Public/Auth Shell rather than duplicating navigation chrome per screen.

### 4. Badges, Tags & Interactive Chips
Keep passive indicators visually distinct from interactive controls:
* **Status / Telemetry Badges**: Passive, non-interactive state or numeric readouts (use semantic status roles and tabular numerals for counts).
* **Metadata Tags**: Static category/attribute labels (distinct from status badges so users do not confuse tags with alerts).
* **Interactive Filter Chips / Tabs**: Clearly hoverable, focusable controls with unambiguous active vs. inactive states (`aria-pressed` / `aria-selected`).
