---
name: sdd-design-ui
description: >-
  Use this skill when designing UI layouts, screens, or complex interactions after `sdd-propose` (or from user sketches/descriptions) before `sdd-plan`. Explores 2-3 design-system-compliant layout options inside an interactive theme- and state-aware HTML prototype, runs a two-pass visual critique, and outputs a locked `ui_spec.md` + `prototype.html` bundle in `docs/designs/YYYY-MM-DD_<name>/`.
---

# SDD Design UI Skill

Use this skill for UI-heavy features, new views, or complex interactive surfaces where visual layout, spatial hierarchy, and edge states should be explored and approved **before** writing an implementation plan.

> **Optional Stage (Full UI Flow vs. Simplified Flow)**
> * **Full UI Flow**: `sdd-propose` → **`sdd-design-ui`** → `sdd-plan` → `sdd-implement` → `sdd-finalize` → `sdd-commit`
> * **Simplified Flow** (backend, refactors, minor UI tweaks): omit `sdd-design-ui` and go straight from `sdd-propose` to `sdd-plan`.

---

## 1. Purpose & Design Philosophy

1. **"Design It Twice" (Divergent Exploration)**: Your first layout is rarely the clearest. Explore **2–3 genuinely distinct layout and interaction structures** with explicit trade-offs so the user can choose a direction or blend strengths across options before engineering effort is spent.
2. **System-Constrained Craft & Two-Pass Critique**: Keep colors, typography, radii, and icon pack locked to `DESIGN.md`. Channel creativity into **focal point clarity, spatial rhythm, progressive disclosure, scannability, responsive collapsing, and edge-state ergonomics** — then critique and visually verify the rendered result.

---

## 2. Inputs & Grounding (Read First)

Before sketching or generating HTML, read:
1. **Target Proposal**: `docs/proposals/YYYY-MM-DD_<name>.md` (if present). Match its exact `YYYY-MM-DD_<name>` stem for the output folder. *(If invoked standalone without a proposal, derive `YYYY-MM-DD_<feature_name>` using today's date.)*
2. **Design System**: `DESIGN.md` — brand direction, supported theme(s), semantic token map, typography, geometry/elevation rules, required states, and anti-patterns. *(If `DESIGN.md` is still marked `Template (Unconfigured)`, either lock initial brand/token choices with the user first or use a clean neutral palette in `prototype.html` and list proposed tokens in `ui_spec.md`.)*
3. **UI Component Guidelines**: `docs/specs/ui_design_guidelines.md` — UI Component Inventory and the **Reuse → Extend → Localize → Create** ladder.
4. **Frontend Conventions**: The frontend/UI component's `AGENTS.md` (e.g., `frontend/AGENTS.md`, or root `AGENTS.md` in a single-repo app) for framework, icon library, and component folder conventions.
5. **User Visual Inputs**: Any sketches, wireframes, or reference screenshots. Extract *spatial structure and user flow* while keeping project tokens unchanged.
6. **Neighboring Views (if extending an existing flow)**: Read relevant existing screen/layout files in the frontend/UI codebase so navigation chrome, spacing, and terminology match the rest of the app.

---

## 3. Non-Negotiable Constraints

* **Tokens & Themes Locked to `DESIGN.md`**:
  * Use the semantic tokens, theme mode(s), and fonts declared in `DESIGN.md`.
  * Never invent off-palette raw hex colors or pair low-contrast text on primary/status fills in any supported theme.
* **Geometry & Elevation Preserved**:
  * Follow whatever corner-radius tiers and elevation/shadow strategy are declared in `DESIGN.md` (do not assume flat-only or specific utility classes unless `DESIGN.md` specifies them).
* **Single Declared Icon Pack**:
  * Every icon in the prototype must correspond 1:1 to a real icon name in the library declared in `DESIGN.md` or the frontend `AGENTS.md` (loaded via browser CDN inside `prototype.html`, or clean placeholders if none is declared yet). Never mix packs or hand-roll inline UI SVGs.
* **Shared Component Discipline**:
  * Every interactive control in the mockup must map cleanly onto existing shared UI primitives listed in `docs/specs/ui_design_guidelines.md` (or clearly scoped `<domain>/` composites).
* **Realism & Visual Evidence**:
  * State the primary focal point, visual hierarchy, and trade-offs explicitly and concisely.
  * Use realistic domain data — never `"Lorem ipsum"`.
  * Whenever browser inspection / Playwright tools are available, **capture and inspect actual rendered screenshots** instead of inferring layout balance from HTML alone.

---

## 4. Procedure

### Phase 1 — Brief & Variant Strategy ("Design It Twice")
Before creating `prototype.html`, clarify the UX frame:
* **Primary user job & single focal CTA**: What is the one `primary` action?
* **Required states**: `Default`, `Empty`, `Loading`, `Error`, plus `Locked / Quota` if applicable.
* **Mobile (`390px`) plan**: What stacks, wraps, or collapses on narrow screens?
* **2–3 Structurally Distinct Directions** (vary layout topology, density, or progressive disclosure — never just cosmetic tweaks):
  * *Option A (e.g., Compact / Utility-First)*: High scannability, inline controls, minimal clicks.
  * *Option B (e.g., Focused / Progressive Disclosure)*: Calmer primary surface with secondary controls tucked into tabs, drawers, or dialogs.
  * *Option C (optional, when genuinely distinct)*: Guided / Split-Canvas or Step-by-Step layout.

### Phase 2 — Build Interactive Exploration Prototype
Create `docs/designs/YYYY-MM-DD_<name>/prototype.html` as a **single, self-contained HTML file** viewable directly in any browser:
* Load the project's declared fonts, styling runtime (vanilla CSS custom properties and/or an optional lightweight utility CDN for standalone browser preview), and declared icon pack CDN, matching the semantic tokens from `DESIGN.md`.
* Wire theme tokens cleanly so switching supported themes happens instantaneously on the root element.
* Include a **minimal, unobtrusive top preview toolbar** (clearly separated as prototype chrome — not part of the product UI) with working controls for:
  1. **Variant Switcher**: `Option A` | `Option B` [| `Option C`]
  2. **Theme Toggle**: `Light` | `Dark` *(include when `DESIGN.md` declares dual themes; omit if single-theme)*
  3. **State Switcher**: `Default` | `Empty` | `Loading` | `Error` [| domain state]
  4. **Viewport Toggle**: `Desktop` (full width) | `Mobile (390px)` (centered 390px frame)
* Preserve the surrounding application shell context so proportions match the real app.

### Phase 3 — Mandatory Two-Pass Self-Critique (Before Presenting)
1. **Pass 1 — Rubric Audit**: Review `prototype.html` against `DESIGN.md` and `docs/specs/ui_design_guidelines.md`:
   * Verified foreground/background contrast on primary and status fills across all supported themes.
   * At most one primary CTA per toolbar, panel, modal, or form footer; secondary/cancel actions visually subordinate and consistently ordered.
   * Corner radii, borders, and elevation/shadow strategy match `DESIGN.md`.
   * Tabular numerals on counters, percentages, and numeric telemetry; flex/grid text containers wrap or truncate cleanly without horizontal overflow.
   * Valid icon names rendered cleanly and realistic domain copy across all states.
2. **Pass 2 — Visual Inspection (when Playwright / browser tools are available)**:
   * Open `prototype.html` in a headless browser and inspect **Desktop (`1280px`)** and **Mobile (`390px`)** across all supported themes, variants, and key states.
   * Fix any clipping, awkward wrapping, cramped spacing, contrast gaps, or horizontal overflow before showing the user.

### Phase 4 — User Review & Iteration
* Present a path/link to `prototype.html` in chat along with a concise comparison table:
  * **Option** | **Layout Approach** | **Strengths** | **Trade-offs** | **Best When**
  * Include a clear recommendation.
* Iterate directly in `prototype.html` based on user feedback (selecting a winner, blending elements across options, refining copy, density, or mobile behavior) until approved.

### Phase 5 — Lock Final Bundle & Handoff
Once the user approves the final design:
1. **Prune `prototype.html`**:
   * Remove rejected options and the Variant Switcher from `prototype.html` so it showcases **only the approved final design** while retaining the supported theme toggle (if dual-theme), `State`, and `Desktop | Mobile` preview controls for implementation & visual verification.
2. **Create `docs/designs/YYYY-MM-DD_<name>/ui_spec.md`** using this structure *(use portable workspace-relative backticks for code paths and relative Markdown links — never `file://` URIs)*:

   ```markdown
   # UI Design Spec: [Feature Name]

   - **Source Proposal**: `docs/proposals/YYYY-MM-DD_<name>.md` (or Standalone)
   - **Interactive Prototype**: `./prototype.html`
   - **Chosen Direction**: (Concise summary of the approved layout and any blended elements)

   ## 1. Layout, Hierarchy & Responsive Behavior
   - **Primary Focal Point & CTA**: ...
   - **Desktop (`>=1024px`)**: ...
   - **Mobile (`390px`)**: ...

   ## 2. Component Mapping (`Reuse → Extend → Localize → Create`)
   | UI Region | Action | Target Component | Props / Slots / Store Notes |
   | :--- | :--- | :--- | :--- |
   | ... | Reuse / Extend / Localize / Create | `<SharedPrimitive>` / `<DomainWidget>` | ... |

   ## 3. Icons & Design Tokens
   - **Icons**: `<IconA>`, `<IconB>`, ...
   - **Token Notes**: Uses existing `DESIGN.md` semantic tokens (or lists any proposed new tokens).

   ## 4. States, Interactions & Microcopy
   - **Default**: ...
   - **Loading**: ...
   - **Empty**: ...
   - **Error**: ...
   - **Locked / Quota** *(if applicable)*: ...
   - **Keyboard & Focus**: ...
   ```

3. **Register in `docs/README.md`**: Add a link to the design bundle under `## Active Work` (`designs/`).
4. **Handoff**: Notify the user that the UI design bundle (`ui_spec.md` + `prototype.html`) is locked and ready for `sdd-plan`.
