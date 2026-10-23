# Screening Room + Power Search — Design Spec

Date: 2026-10-23  
Project: Search Engine  
Status: Awaiting approval before implementation

## Decision

Build the public search experience as a quiet, media-first “screening room” with a small set of power-search affordances. The product should feel fast and editorial rather than like an admin panel: the query is primary, results are the visual focus, and source/coverage information remains honest and easy to scan.

This direction extends the existing `DESIGN.md` instead of replacing it. It also consolidates the current layered CSS polish into one coherent runtime system so later changes have one canonical owner.

## Goals

- Make search and result quality immediately legible on desktop and mobile.
- Give thumbnails and preview controls a clear, stable visual hierarchy.
- Keep the user oriented during cached/local/live loading, partial provider failure, empty results and pagination.
- Preserve URL-restored query/filter state and return-to-results scroll position when opening a result and going back.
- Make active filters, duplicate/alternate sources and provider coverage understandable without adding noise.
- Preserve keyboard access, reduced-motion behavior, touch target sizes and the existing native-select ownership decision.

## Non-goals

- No backend, ranking, provider, preview-policy or database changes.
- No provider branding, casino/neon treatment, autoplay feed or invented completeness claim.
- No new frontend framework or dependency.
- No change to the existing search semantics for combined terms, filters or `Show more`.

## Experience structure

### 1. Quiet chrome

The page opens directly into the search task. A minimal neutral label may orient the user, but no infrastructure or BlackServ branding is added. The page title and status copy stay honest and concise.

### 2. Search command zone

- One dominant search field with a single clear submit action.
- Sort and content-class segmentation remain secondary controls.
- Provider, quality, duration and age-check remain behind the Filters action with an active count.
- Combined terms and `+` query syntax are explained in the ready state without competing with the input.

### 3. Coverage/status rail

The result summary is split into two levels: primary visible/cached count and secondary live-source/fresh-match availability. Loading, stale, partial failure and retry states keep the result frame stable and never replace usable cached results unnecessarily.

### 4. Media-first result grid

- Four columns only at wide desktop widths, three at normal desktop, two at tablet, one on mobile.
- A 16:9 frame is reserved before media loads so cards never jump.
- The card is an image object rather than a heavy bordered panel.
- Provider, quality, duration and preview state are compact overlays; title and useful metadata sit below the image.
- Missing thumbnails retain the same geometry with a deliberate neutral placeholder.
- Duplicate matches collapse into one card and expose alternate-source count without hiding source access.

### 5. Preview behavior

Preview is user-controlled on touch and hover-enhanced only for fine pointers. Play/stop has a stable 44px target, busy/error states, and a persistent per-session suppression path for known-broken previews. A failed preview never removes or collapses the result card.

### 6. Mobile behavior

- Sticky search zone compresses while scrolling down and expands when scrolling up or focused.
- The result feed remains one column with full-width media.
- Filters use the existing modal bottom-sheet contract, focus trap and focus restoration.
- No horizontal filter strip or competing scroll owner is introduced.

## Visual system

Keep the existing dark cinematic palette and token names from `DESIGN.md`: near-black page, graphite surfaces, off-white primary text, cool-gray secondary text, restrained neutral focus/active states. Typography remains system-first with stronger title contrast and quieter metadata. Use depth, spacing and image composition for premium character; avoid gradients that imply a brand or platform.

The runtime owner remains `frontend/styles.css`; `DESIGN.md` must be updated alongside any system-level token changes. Markup ownership remains `frontend/index.html`; interaction/state ownership remains `frontend/app.js`.

## Accessibility and resilience

- Preserve semantic links/buttons, visible `:focus-visible`, keyboard submit, Escape behavior and modal focus restoration.
- Keep all interactive targets at least 44px where practical.
- Honor `prefers-reduced-motion` and avoid hover-only access to important data.
- Keep stale responses from overwriting a newer search, block duplicate submits, and offer retry for recoverable failures.
- Preserve cached results during live-source failure and communicate unavailable sources separately.

## Verification plan

Before completion: run the strict frontend design audit, the project accessibility/localization checks, the full Python test suite, frontend paging tests, `git diff --check`, and browser checks for ready/loading/success/empty/error/partial-live states at mobile and desktop widths, including keyboard focus, reduced motion and back-navigation restoration.

## Approval gate

Implementation starts only after the user approves this selected direction. After approval, create the implementation plan with `superpowers:writing-plans`, then execute it with the existing vanilla frontend architecture.
