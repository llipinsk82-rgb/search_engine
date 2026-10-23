# Screening Room + Power Search Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Consolidate the search frontend into a coherent premium Screening Room experience with honest coverage/status cues, reliable result restoration, and resilient media-first cards while preserving all current search semantics.

**Architecture:** Keep the dependency-free HTML/CSS/JavaScript frontend and existing FastAPI contracts. Make `frontend/index.html` the semantic shell owner, `frontend/styles.css` the single canonical visual/token owner, and `frontend/app.js` the state/interaction owner. Tighten the existing snapshot/back-navigation flow instead of introducing a router or framework.

**Tech Stack:** HTML5, CSS3, vanilla JavaScript, PWA service worker, pytest, Node test runner, existing FastAPI API.

**Spec:** `docs/superpowers/specs/2026-10-23-screening-room-premium-ui-design.md`

## Global Constraints

- No backend, ranking, provider, preview-policy or database changes.
- No provider branding, casino/neon treatment, autoplay feed or invented completeness claim.
- No new frontend framework or dependency.
- Preserve combined-term search semantics, filters, URL/hash state, `Show more`, preview policy and API payloads.
- Keep native selects as the maintained Select/Listbox ownership decision.
- Keep 44px effective touch targets, visible focus, reduced motion and one document scroll owner.
- Update `DESIGN.md` together with any system-level token change.

## Review Focus

- **Back from a deep result:** returning from an outbound result must restore the same query, loaded pages, target card and scroll position without a needless fresh reset; pin this in the frontend paging/navigation tests in Task 3.
- **Partial live failure:** cached results remain usable while unavailable providers are communicated separately; pin status rendering in Task 3.
- **Broken or missing media:** thumbnail/preview failure keeps a stable card geometry and removes only the unavailable affordance; pin DOM/CSS contracts in Task 2 and media tests in Task 3.
- **Narrow viewport and keyboard:** sticky mobile search, filters sheet, focus restoration and no horizontal overflow remain usable; pin responsive/accessibility contracts in Task 2 and browser checks in Task 4.
- **Layered-style drift:** old duplicate CSS overrides must not silently win over the new tokens; pin canonical-owner/audit checks in Task 2 and Task 4.

## File Map

- Modify `frontend/index.html`: semantic search shell, coverage rail, result toolbar and card template only; preserve IDs consumed by `app.js` and tests.
- Modify `frontend/styles.css`: replace layered/duplicated premium overrides with one ordered token/component stylesheet and responsive states.
- Modify `frontend/app.js`: state restoration, coverage/status copy, active-filter summary and safe preview/card state bindings; no API contract changes.
- Modify `frontend/sw.js`: bump cache version only when the accepted frontend ships.
- Modify `tests/test_frontend_contract.py` and `tests/test_frontend_paging.cjs`: pin the new semantic and navigation contracts.
- Update `DESIGN.md`: record the selected Screening Room direction and any changed tokens/interaction decisions.

### Task 1: Lock the semantic and navigation contracts before styling

**Files:**
- Modify: `tests/test_frontend_contract.py`
- Modify: `tests/test_frontend_paging.cjs`
- Modify: `frontend/index.html` only if a test needs a missing stable hook

**Interfaces:**
- Consumes: current IDs (`#search-form`, `#q`, `#sort`, `#filters-open`, `#filter-sheet`, `#status`, `#live-detail`, `#results`, `#more`).
- Produces: explicit contracts for one coverage/status rail, stable card item IDs, active-filter count, and snapshot restoration.

- [ ] **Step 1: Add failing static contracts**

Add tests asserting the semantic shell has one primary search action, a separate cached/live status hierarchy, a stable result-card target hook, visible filter count affordance, and no duplicate secondary-filter strip in compact layouts. Add assertions that the CSS contains one canonical token block and no legacy `.meta`/`.subline` card owners.

- [ ] **Step 2: Add failing paging/navigation cases**

Extend the Node harness with a fixture that saves a deep result snapshot, simulates a return, and asserts query/filter state, loaded result count, target item and scroll restoration are retained. Add a stale-search generation case proving a late response cannot replace a newer result set.

- [ ] **Step 3: Run the targeted tests and verify RED**

Run:

```powershell
.venv\Scripts\python.exe -m pytest -q tests/test_frontend_contract.py
node --test tests/test_frontend_paging.cjs
```

Expected: the new contracts fail against the current layered stylesheet/restore behavior.

### Task 2: Implement the canonical Screening Room shell and visual system

**Files:**
- Modify: `frontend/index.html`
- Modify: `frontend/styles.css`
- Modify: `DESIGN.md`

**Interfaces:**
- Consumes: IDs and semantics locked in Task 1; existing native selects and card template hooks.
- Produces: one ordered CSS token/component system; stable 16:9 media geometry; responsive 4/3/2/1-column behavior; accessible filter sheet and card states.

- [ ] **Step 1: Replace the current stylesheet with one ordered layer**

Retain the existing token names and values unless the design requires a documented change. Merge the currently duplicated base, premium, v2 and v3 sections into one declaration per component. Keep the media-first card, restrained neutral palette, explicit focus ring, skeleton/state panels, scrollbar baseline and reduced-motion rules.

- [ ] **Step 2: Refine the semantic shell**

Keep the current API-facing IDs. Add only the minimum markup needed to make the search zone, coverage rail, active filters and result grid read as distinct regions. Preserve the existing filter dialog semantics and card links; do not add fake provider badges or unsupported metadata.

- [ ] **Step 3: Pin responsive and accessibility CSS**

Ensure mobile collapses to one result column, keeps a readable segmented control, hides secondary filters behind the sheet, reserves media geometry, and never creates horizontal overflow. Keep `:focus-visible`, forced-colors support, reduced motion and 44px controls.

- [ ] **Step 4: Update design context**

Record the selected Screening Room + Power Search direction, canonical CSS ownership, coverage/status hierarchy and any token changes in `DESIGN.md` without deleting existing product constraints.

- [ ] **Step 5: Run Task 2 contracts**

Run:

```powershell
.venv\Scripts\python.exe -m pytest -q tests/test_frontend_contract.py
git diff --check
```

Expected: all frontend contract tests pass and the stylesheet has no whitespace/errors.

### Task 3: Harden state, status and media interactions

**Files:**
- Modify: `frontend/app.js`
- Modify: `tests/test_frontend_paging.cjs`
- Modify: `tests/test_frontend_contract.py` where behavior contracts are static

**Interfaces:**
- Consumes: existing `saveBrowsePosition`, `restoreBrowseSnapshot`, `restoreBrowsePosition`, `searchGeneration`, `liveStatusText`, `resultCard` and provider media policies.
- Produces: deterministic `save/restore` behavior, honest status copy, active-filter summary updates, and stable thumbnail/preview failure handling.

- [ ] **Step 1: Make browse snapshots versioned and route-safe**

Save the canonical hash state plus loaded items/buffers and target ID. On boot/pageshow, restore the snapshot only when it matches the current route and query state; otherwise perform the normal search. Restore the exact target card or stored scroll offset after rendering, without forcing an unnecessary top reset.

- [ ] **Step 2: Preserve usable results through live refresh failures**

Keep cached cards rendered while live providers refresh or fail. Render the primary visible/cached count separately from live-source/fresh-match detail, and make retry re-use the current state without duplicating cards.

- [ ] **Step 3: Tighten card media states**

Keep the reserved frame for missing thumbnails, hide only failed preview controls, preserve the title/source link, and ensure hover preview remains fine-pointer-only while manual play remains available on touch.

- [ ] **Step 4: Add behavior assertions**

Pin snapshot route matching, late-response cancellation, partial live status, duplicate prevention, failed thumbnail retry and preview suppression in the existing test harness without changing public API payload names.

- [ ] **Step 5: Run targeted behavior tests**

```powershell
node --test tests/test_frontend_paging.cjs
.venv\Scripts\python.exe -m pytest -q tests/test_frontend_contract.py tests/test_search_api.py
```

Expected: all targeted tests pass.

### Task 4: Verify, audit and prepare the release artifact

**Files:**
- Modify: `frontend/sw.js` only for the accepted release cache bump
- Modify: `docs/SEARCH_ENGINE_HANDOFF.md` with rendered QA evidence

**Interfaces:**
- Consumes: completed frontend and tests from Tasks 1–3.
- Produces: audit-clean, test-verified, browser-checked UI release candidate.

- [ ] **Step 1: Run the strict premium audit**

```powershell
.venv\Scripts\python.exe C:\Users\lukas\.codex\plugins\cache\openai-curated-remote\frontend-design-premium\1.4.0\skills\frontend-design-premium\scripts\audit_project.py . --mode strict --config premium-ui.json
```

Resolve every applicable finding, especially token ownership, duplicate controls, false affordances and accessibility.

- [ ] **Step 2: Run the full project verification**

```powershell
.venv\Scripts\python.exe -m pytest -q
node --test tests/test_frontend_paging.cjs
git diff --check
```

- [ ] **Step 3: Exercise the browser matrix**

Check ready, loading, success, empty, error, partial-live, preview-failure, filters-open, keyboard focus, reduced motion and back-navigation at desktop, tablet and narrow mobile widths. Confirm no horizontal overflow and no layout shift when media fails.

- [ ] **Step 4: Record release evidence**

Document commands, screenshots/URLs, known provider preview limitations and the exact frontend/service-worker cache versions in `docs/SEARCH_ENGINE_HANDOFF.md`. Do not claim production deployment until the rendered candidate is accepted.

- [ ] **Step 5: Commit the coherent frontend release**

```powershell
git add frontend/index.html frontend/styles.css frontend/app.js frontend/sw.js DESIGN.md tests docs
git commit -m "feat: ship screening room premium search ui"
```

## Execution Notes

Implement task-by-task with a test after each task. Do not mix backend/provider changes into this plan. If browser verification exposes a behavior mismatch, stop the release claim, fix the relevant task and rerun the full verification sequence.
