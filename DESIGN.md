<!-- NOTE: Optional for UI projects; symlink to workspace root as `DESIGN.md -> docs/DESIGN.md`. For backend-only, CLI, or docs-only projects without a UI, delete this file and `specs/ui_design_guidelines.md`, and remove their links from `README.md`. -->
# Application Design System (`DESIGN.md`)

> **Status: Template (Unconfigured)** — Until customized for this project, treat the placeholders below as structural anchors. Do **not** assume or emit unconfigured token/class names in application code; inspect the existing frontend codebase or ask the user to lock initial design tokens first.

### Split of Responsibilities
* **`DESIGN.md` (this file)** owns visual language: brand personality, theme policy, semantic token mapping, typography, geometry/elevation, layout, interaction states, microcopy voice, and visual anti-patterns.
* **[`specs/ui_design_guidelines.md`](./specs/ui_design_guidelines.md)** owns component architecture: the **Reuse → Extend → Localize → Create** ladder, the live **UI Component Inventory**, and shared primitive contracts.

---

## 1. Brand Identity, Aesthetic Direction & Theme Policy

Replace the prompts below with concrete choices (3–5 short lines) so coding agents make consistent visual decisions instead of defaulting to generic templates:

* **Product & Audience**: *(e.g., B2B operations dashboard / consumer journaling app / developer CLI docs)*
* **Aesthetic Personality**: *(e.g., crisp & utilitarian / warm & editorial / dense data-first / airy & minimal)*
* **Theme Policy**: *(choose one: `Light-only` | `Dark-only` | `Light + Dark + System`)* — if supporting multiple themes, persist the user's choice and apply the active theme before first paint to prevent a flash of wrong theme (FOUC).
* **Accent Discipline**: *(define 1 primary brand accent paired with high-contrast foreground ink, plus muted semantic status families: `success`, `warning`, `danger`, `info`)*

---

## 2. Styling Mechanism & Semantic Token Map

**Core Rule**: Reference semantic tokens or theme roles in components — **never** scatter raw magic hex/RGB values or ad-hoc color overrides across UI templates.

* **Stack & Token Mechanism**: *(e.g., CSS custom properties, Tailwind `@theme`, CSS Modules, shadcn/ui variables, MUI/Chakra theme object, or mobile design tokens)*
* **Token Definition File(s)**: *(path to the single source of truth, e.g., `frontend/src/styles/tokens.css`)*

Map your project's real token names onto these semantic roles (delete unused roles or add domain-specific ones):

| Role Group | Semantic Roles | Purpose | Project Token / Value |
| :--- | :--- | :--- | :--- |
| **Surfaces** | `canvas`, `surface`, `surface-subtle`, `surface-elevated`, `backdrop` | Page background, primary containers, nested areas/resting inputs, hover/raised panels, modal scrims | *(fill in)* |
| **Borders & Focus** | `border-subtle`, `border-default`, `border-strong`, `focus-ring` | Internal dividers, default outlines, emphasis/hover borders, keyboard focus indicator | *(fill in)* |
| **Text / Ink** | `text-primary`, `text-secondary`, `text-muted`, `text-disabled` | Headings/body, labels, descriptions/hints/placeholders, disabled text & ghost icons | *(fill in)* |
| **Primary Accent** | `primary`, `primary-hover`, `on-primary`, `primary-soft`, `on-primary-soft` | Single highest-priority CTA fill, hover state, foreground ink (verify WCAG AA >= 4.5:1 across all supported themes), subtle highlight fill & ink | *(fill in)* |
| **Status Roles** | `success`, `warning`, `danger`, `info` *(each with solid/soft/border/foreground as needed)* | Feedback banners, status badges, validation errors, destructive confirmations | *(fill in)* |

---

## 3. Typography & Numeric Formatting

Declare font families and a compact typographic scale:

* **`display`**: *(brand wordmark, page titles, KPI figures — or same as `sans`)*
* **`sans`**: *(body copy, labels, controls, navigation)*
* **`mono`**: *(IDs, code, keyboard shortcuts, numeric telemetry)*

| Role | Family | Size / Line-Height | Weight | Usage |
| :--- | :--- | :--- | :--- | :--- |
| `page-title` | `display` | *(e.g., 24–28px)* | *(e.g., 700)* | Top-level screen headings |
| `section-title` | `display` / `sans` | *(e.g., 18–20px)* | *(e.g., 600)* | Modal titles, major sections, KPI values |
| `card-title` | `sans` | *(e.g., 15–16px)* | *(e.g., 600)* | Panel and group headings |
| `body` | `sans` | *(e.g., 14px / 1.45)* | *(e.g., 400)* | Primary prose and input values |
| `caption / meta` | `sans` | *(e.g., 12–13px)* | *(e.g., 400)* | Descriptions, helper text, metadata |
| `control-label` | `sans` | *(e.g., 13–14px)* | *(e.g., 500–600)* | Buttons, nav links, form labels |
| `code / mono` | `mono` | *(e.g., 12–13px)* | *(e.g., 500)* | Inline code, shortcuts, numeric badges |

* **Tabular Numerals**: Apply `tabular-nums` (or equivalent monospace figure setting) on counters, timers, currencies, percentages, tables, and live metrics so values align and do not jitter when updated.

---

## 4. Geometry, Elevation, Layout & Iconography

Define your intentional structural rules once so screens stay cohesive:

* **Corner Radius Scale**: *(choose 2–3 intentional tiers — e.g., sharp `0–4px`, balanced `6–8px`, or soft `12–16px` + pill/circle for badges and toggles. Rule: never nest a larger corner radius inside a smaller parent container.)*
* **Elevation Strategy**: *(choose one: `flat hairline borders (no card shadows)` | `subtle layered shadows` | `shadows reserved for floating overlays only` — document exact levels for cards vs. dropdowns/modals.)*
* **Layout Shell & Breakpoints**: *(max content width, sidebar/header shell, grid rhythm, and responsive collapse breakpoint — e.g., stack multi-column layouts cleanly on narrow viewports.)*
* **Overflow Safety**: Ensure flex/grid text containers allow shrinking and wrapping or truncation so long dynamic strings never trigger horizontal scroll.
* **Single Icon Source**: *(declare one icon library, e.g., Lucide, Heroicons, Tabler, Phosphor, or Material Symbols — never mix icon packs or hand-roll ad-hoc inline UI SVGs.)*

---

## 5. Interaction, Accessibility & Required View States

* **Keyboard Focus**: Every interactive element has a clearly visible keyboard focus indicator (`:focus-visible`).
* **Accessible Controls**: Pair inputs with explicit labels (or `aria-label` for icon-only controls), maintain contrast across all supported themes, and support `Escape` dismissal and focus management in overlays.
* **Pending & Double-Submit Protection**: Show pending feedback and disable mutating actions while an async request is in flight.
* **Motion & Reduced Motion**: *(define transition speeds/easings)* — always respect `prefers-reduced-motion: reduce`.
* **Required View States** *(for every data-driven screen or surface)*:
  1. **Default**: Normal populated state with clear focal point.
  2. **Loading**: Calm spinner or structured skeleton matching target layout.
  3. **Empty**: Clear explanation + single resolving CTA when the user can act.
  4. **Error**: Inline, human-readable error message with a `Retry` / recovery action.
  5. **Disabled**: Clearly muted and non-interactive state.
  6. **Domain States *(optional)***: *(e.g., `Read-only`, `Offline`, `Archived`, or `Locked / Quota` — avoid alarming error colors for non-error states.)*

---

## 6. Voice & Microcopy

* **Casing**: *(e.g., sentence case for headings, labels, and buttons)*
* **Action Labels**: Concise, verb-first labels (`Create`, `Save changes`, `Retry`, `Delete`).
* **Error & Empty Copy**: Plain language stating what happened and the next step — avoid raw error codes or blaming the user.

---

## 7. Project Anti-Patterns ("Never Do") & Visual Self-Review Checklist

### Never Do
* Scatter raw magic hex/RGB values or bypass the declared semantic token system.
* Pair low-contrast text with accent, status, or surface fills in any supported theme.
* Place competing primary CTAs side-by-side in the same toolbar, panel, modal, or form footer.
* Mix multiple icon packs or hand-roll duplicates of existing shared UI primitives.
* Ship views without loading, empty, error, and disabled states or with narrow-viewport overflow.
* *(Add project-specific bans here — e.g., disallowed radii, drop shadows, gradients, or copy terms.)*

### Visual Self-Review Checklist
Before finishing any UI task, inspect at desktop (`1280px+`) and mobile (`390px`) — via headless browser / Playwright screenshots when available:
- [ ] **Theme Parity**: Legible, balanced contrast across all supported themes declared in Section 1.
- [ ] **Token Purity**: Zero raw magic colors or unconfigured placeholder token names in components.
- [ ] **Geometry & Elevation Consistency**: Corner radii and shadows follow Section 4.
- [ ] **Single Focal CTA**: At most one primary CTA per action group; secondary/cancel actions visually subordinate.
- [ ] **Overflow & Tabular Numerals**: Zero horizontal overflow at `390px`; tabular numerals on dynamic metrics.
- [ ] **State Completeness**: Default, loading, empty, error, disabled, and any applicable domain states handled.
