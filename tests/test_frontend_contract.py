from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_age_check_frontend_contract_is_consistent() -> None:
    index = (ROOT / "frontend" / "index.html").read_text(encoding="utf-8")
    app = (ROOT / "frontend" / "app.js").read_text(encoding="utf-8")
    assert 'id="age-check"' in index
    assert 'class="age-check"' in index
    assert 'document.querySelector("#age-check")' in app
    assert 'item.age_check_status === "required"' in app
    assert '<option value="not_required">No age check</option>' in index
    assert 'item.age_check_status === "not_required"' not in app


def test_preview_supports_desktop_hover_and_manual_play_button() -> None:
    html = (ROOT / "frontend" / "index.html").read_text(encoding="utf-8")
    app = (ROOT / "frontend" / "app.js").read_text(encoding="utf-8")
    css = (ROOT / "frontend" / "styles.css").read_text(encoding="utf-8")
    assert 'class="motion-preview"' in html
    assert 'class="preview-toggle"' in html
    assert 'aria-label="Play preview"' in html
    assert 'previewToggle.addEventListener("click"' in app
    preview_start = app[app.index("function startMotionPreview("):app.index("function durationText(")]
    assert "IntersectionObserver" not in preview_start
    assert 'const HOVER_PREVIEW_DELAY_MS = 300;' in app
    assert 'window.matchMedia("(hover: hover) and (pointer: fine)")' in app
    assert 'mediaFrame.addEventListener("pointerenter"' in app
    assert 'mediaFrame.addEventListener("pointerleave"' in app
    assert ".preview-toggle {" in css


def test_mobile_feed_is_single_column() -> None:
    css = (ROOT / "frontend" / "styles.css").read_text(encoding="utf-8")
    mobile = css[css.index("@media (max-width: 680px)"):]
    assert "grid-template-columns: 1fr" in mobile
    assert "aspect-ratio: 16 / 9" in mobile
    assert ".quality { left:" in css
    assert ".duration { right:" in css


def test_prefetches_next_page_before_show_more() -> None:
    app = (ROOT / "frontend" / "app.js").read_text(encoding="utf-8")
    assert "let prefetchedPage = null;" in app
    assert "let prefetchPromise = null;" in app
    assert "async function prepareNextPage(payload, generation)" in app
    assert "function startPrefetch(payload, generation)" in app
    load_more = app[app.index("async function loadMore()"):app.index("async function search(")]
    assert "let page = prefetchedPage;" in load_more
    assert "await prefetchPromise" in load_more
    assert "startPrefetch(payload, generation);" in load_more
    assert "requestLive(payload, generation, nextLivePage, { commit: false })" in app


def test_provider_media_bypasses_service_worker() -> None:
    sw = (ROOT / "frontend" / "sw.js").read_text(encoding="utf-8")
    html = (ROOT / "frontend" / "index.html").read_text(encoding="utf-8")
    app = (ROOT / "frontend" / "app.js").read_text(encoding="utf-8")
    assert "url.origin !== self.location.origin" in sw
    assert 'url.pathname.startsWith("/thumb-proxy")' in sw
    assert 'url.pathname.startsWith("/thumb/")' in sw
    assert 'referrerpolicy="no-referrer"' in html
    assert 'motion.referrerPolicy = "no-referrer"' in app



def test_card_media_is_policy_driven() -> None:
    app = (ROOT / "frontend" / "app.js").read_text(encoding="utf-8")
    assert 'const providerMediaPolicies = new Map();' in app
    assert 'function resolveThumbnailUrl(item)' in app
    assert 'function previewEligible(item)' in app
    assert 'const failedPreviewIds = new Set();' in app
    assert 'sessionStorage' in app
    assert 'item.provider === "thumbzilla" || item.provider === "tube8"' not in app
    assert '`/api/thumb/${encodeURIComponent(item.id)}?refresh=true&_=${Date.now()}`' in app
    assert 'preview.dataset.healAttempt' in app
    assert '4000' in app
    assert '/api/preview-proxy?provider=' in app

def test_search_submit_runs_once() -> None:
    app = (ROOT / "frontend" / "app.js").read_text(encoding="utf-8")
    start = app.index('form.addEventListener("submit"')
    end = app.index("});", start) + 3
    assert app[start:end].count("search({ resetScroll: true });") == 1


def test_premium_visual_contract_is_media_first_and_responsive() -> None:
    css = (ROOT / "frontend" / "styles.css").read_text(encoding="utf-8")
    for token in ("--bg-page:", "--surface-soft:", "--text-primary:", "--text-muted:", "--radius-media:"):
        assert token in css
    assert "grid-template-columns: repeat(3, minmax(0, 1fr))" in css
    tablet = css[css.index("@media (max-width: 960px)"):css.index("@media (max-width: 680px)")]
    assert "grid-template-columns: repeat(2, minmax(0, 1fr))" in tablet
    mobile = css[css.index("@media (max-width: 680px)"):]
    assert "grid-template-columns: 1fr" in mobile
    card_block = css[css.index(".card {"):css.index("}", css.index(".card {"))]
    assert "border: 1px solid" not in card_block
    assert "aspect-ratio: 16 / 9" in css


def test_hover_motion_is_fine_pointer_only() -> None:
    css = (ROOT / "frontend" / "styles.css").read_text(encoding="utf-8")
    assert "@media (hover: hover) and (pointer: fine)" in css
    hover = css[css.index("@media (hover: hover) and (pointer: fine)"):]
    assert ".card:hover" in hover
    assert "transform:" in hover


def test_filter_sheet_is_desktop_drawer_and_mobile_bottom_sheet() -> None:
    css = (ROOT / "frontend" / "styles.css").read_text(encoding="utf-8")
    assert ".filter-sheet-panel {" in css
    assert "width: min(420px, calc(100vw - 32px));" in css
    mobile = css[css.index("@media (max-width: 680px)"):]
    assert ".filter-sheet-panel" in mobile
    assert "width: 100%;" in mobile


def test_mobile_search_zone_is_sticky_and_touch_targets_are_large() -> None:
    css = (ROOT / "frontend" / "styles.css").read_text(encoding="utf-8")
    mobile = css[css.index("@media (max-width: 680px)"):]
    assert ".search-shell" in mobile
    assert "position: sticky" in mobile
    assert "min-height: 44px" in css

def test_premium_mobile_has_no_horizontal_filter_strip() -> None:
    html = (ROOT / "frontend" / "index.html").read_text(encoding="utf-8")
    css = (ROOT / "frontend" / "styles.css").read_text(encoding="utf-8")
    mobile = css[css.index("@media (max-width: 680px)"):]
    assert "overflow-x: auto" not in mobile
    assert 'id="filters-open"' in html
    assert 'class="secondary-filters"' not in html

def test_keyboard_focus_is_explicit() -> None:
    css = (ROOT / "frontend" / "styles.css").read_text(encoding="utf-8")
    assert ":focus-visible" in css
    assert "var(--focus-ring)" in css


def test_cards_ui_v2_separates_primary_and_live_status() -> None:
    app = (ROOT / "frontend" / "app.js").read_text(encoding="utf-8")
    assert 'const liveDetailEl = document.querySelector("#live-detail");' in app
    assert 'function setPrimaryStatus(text)' in app
    assert 'function setLiveDetail(text)' in app
    assert 'liveDetailEl.textContent = text || "";' in app
    assert 'statusEl.textContent = liveStatusText' not in app
    assert 'cached matches · live:' not in app


def test_live_fetch_size_covers_the_visible_page() -> None:
    app = (ROOT / "frontend" / "app.js").read_text(encoding="utf-8")
    assert "const PAGE_SIZE = 40;" in app
    assert "const requestedLimit = PAGE_SIZE;" in app
    assert "requestedLimit: PAGE_SIZE," in app


def test_live_status_exposes_fresh_match_count() -> None:
    app = (ROOT / "frontend" / "app.js").read_text(encoding="utf-8")
    assert "fresh matches" in app
    assert "item.fetched" in app


def test_sort_selector_state_and_payload_contract() -> None:
    html = (ROOT / "frontend" / "index.html").read_text(encoding="utf-8")
    app = (ROOT / "frontend" / "app.js").read_text(encoding="utf-8")
    expected_values = ["relevance", "newest", "views", "rating", "longest", "shortest"]
    sort_start = html.index('id="sort"')
    sort_end = html.index('</select>', sort_start)
    sort_html = html[sort_start:sort_end]
    for value in expected_values:
        assert f'value="{value}"' in sort_html
    assert 'const sortSelect = document.querySelector("#sort");' in app
    assert 'if (sortSelect.value !== "relevance") params.set("sort", sortSelect.value);' in app
    assert 'const sort = params.get("sort") || "relevance";' in app
    assert 'if (payload.sort) livePayload.sort = payload.sort;' in app
    assert app.count('if (stateParams.has("sort")) payload.sort = stateParams.get("sort");') >= 2
    assert 'sortSelect.addEventListener("change", () => search({ resetScroll: true }));' in app
    assert 'sortSelect.value = "relevance";' in app

def test_optional_sort_metadata_is_rendered_without_fake_placeholders() -> None:
    html = (ROOT / "frontend" / "index.html").read_text(encoding="utf-8")
    app = (ROOT / "frontend" / "app.js").read_text(encoding="utf-8")
    for hook in ('class="published"', 'class="views"', 'class="rating"'):
        assert hook in html
    assert 'function publishedText(value)' in app
    assert 'function viewsText(value)' in app
    assert 'function ratingText(percent, count)' in app
    assert 'item.published_at' in app
    assert 'item.views' in app
    assert 'item.rating_percent' in app
    assert 'item.rating_count' in app
    assert '0 views' not in app


def test_non_relevance_visible_pool_is_not_round_robin_blended() -> None:
    app = (ROOT / "frontend" / "app.js").read_text(encoding="utf-8")
    assert 'function sortVisibleItems(items, sort)' in app
    assert 'function mergeLiveAndLocal(liveItems, localItems, sort, limit = PAGE_SIZE)' in app
    assert 'if (sort === "relevance") return blendLiveAndLocal(liveItems, localItems, limit);' in app
    assert app.count('partitionMergedPage(') >= 3


def test_content_class_filter_state_and_payload_contract() -> None:
    html = (ROOT / "frontend" / "index.html").read_text(encoding="utf-8")
    app = (ROOT / "frontend" / "app.js").read_text(encoding="utf-8")
    assert '<input id="content-class" type="hidden" value="">' in html
    for value in ("", "amateur", "studio"):
        assert f'data-content-class="{value}"' in html
    assert 'data-content-class="unknown"' not in html
    assert '>Production</button>' in html
    assert 'const contentClassInput = document.querySelector("#content-class");' in app
    assert 'if (getContentClassValue()) params.set("content_class", getContentClassValue());' in app
    assert 'setContentClassValue(params.get("content_class") || "");' in app
    assert 'if (payload.content_class) livePayload.content_class = payload.content_class;' in app
    assert app.count('if (stateParams.has("content_class")) payload.content_class = stateParams.get("content_class");') >= 2
    assert 'setContentClassValue("");' in app

def test_content_class_metadata_is_minimal_and_never_title_inferred() -> None:
    html = (ROOT / "frontend" / "index.html").read_text(encoding="utf-8")
    app = (ROOT / "frontend" / "app.js").read_text(encoding="utf-8")
    assert 'class="content-class"' in html
    assert 'class="studio"' in html
    assert 'item.content_class === "amateur" ? "Amateur" : ""' in app
    assert 'item.studio || ""' in app
    assert 'Unknown' not in app
    assert 'item.title.toLowerCase' not in app
    assert 'item.title.includes' not in app


def test_premium_shell_has_primary_and_secondary_filter_hierarchy() -> None:
    html = (ROOT / "frontend" / "index.html").read_text(encoding="utf-8")
    assert 'class="search-shell"' in html
    assert 'class="primary-controls"' in html
    primary = html[html.index('class="primary-controls"'):html.index('</div>', html.index('class="primary-controls"'))]
    assert 'id="sort"' in primary
    assert 'class="content-segment"' in html
    assert 'id="provider"' not in primary
    assert 'id="quality"' not in primary
    assert 'id="duration"' not in primary


def test_screening_room_shell_exposes_one_coverage_rail() -> None:
    html = (ROOT / "frontend" / "index.html").read_text(encoding="utf-8")
    assert 'class="results-rail"' in html
    assert 'class="result-summary"' in html
    assert 'class="live-detail"' in html
    assert html.count('id="status"') == 1
    assert html.count('id="live-detail"') == 1


def test_stylesheet_has_single_canonical_card_owner() -> None:
    css = (ROOT / "frontend" / "styles.css").read_text(encoding="utf-8")
    assert css.count(".card {") == 1
    assert css.count(".search-shell {") == 1
    assert "/* Premium brandless media-first redesign */" not in css
    assert "/* Premium v3 staging" not in css


def test_snapshot_restore_restores_provider_filter() -> None:
    app = (ROOT / "frontend" / "app.js").read_text(encoding="utf-8")
    restore = app[app.index("function restoreBrowseSnapshot("):app.index("async function restoreBrowsePosition(")]
    assert "setProviderValue(saved.provider);" in restore
    assert "function setProviderValue(value)" in app
    assert "providerSelect.append(option);" in app


def test_keyboard_actions_do_not_clear_focus() -> None:
    html = (ROOT / "frontend" / "index.html").read_text(encoding="utf-8")
    assert 'onclick="this.blur()"' not in html
    assert 'onclick="return true"' in html

def test_results_grid_is_not_live_region_and_status_is() -> None:
    html = (ROOT / "frontend" / "index.html").read_text(encoding="utf-8")
    results_start = html.index('id="results"')
    results_tag = html[results_start:html.index('>', results_start) + 1]
    assert "aria-live" not in results_tag
    status_start = html.index('id="status"')
    status_tag = html[status_start:html.index('>', status_start) + 1]
    assert 'role="status"' in status_tag
    assert 'aria-live="polite"' in status_tag
    assert 'aria-atomic="true"' in status_tag


def test_preview_button_is_not_nested_inside_media_link() -> None:
    html = (ROOT / "frontend" / "index.html").read_text(encoding="utf-8")
    template = html[html.index('<template id="card-template">'):html.index('</template>')]
    media = template[template.index('class="media-frame"'):]
    thumb_start = media.index('class="thumb"')
    thumb_end = media.index('</a>', thumb_start)
    assert 'class="preview-toggle"' not in media[thumb_start:thumb_end]
    assert media.index('class="preview-toggle"') > thumb_end


def test_mobile_filter_sheet_contract() -> None:
    html = (ROOT / "frontend" / "index.html").read_text(encoding="utf-8")
    app = (ROOT / "frontend" / "app.js").read_text(encoding="utf-8")
    for hook in (
        'id="filters-open"', 'id="filter-sheet"', 'role="dialog"',
        'aria-modal="true"', 'id="filters-close"', 'id="filters-reset"',
        'id="filters-apply"', 'class="filter-fields"',
    ):
        assert hook in html
    for fn in (
        "function openFilterSheet()",
        "function closeFilterSheet(",
        "function applyFilterSheet()",
        "function resetSecondaryFilters()",
        "function trapFilterSheetFocus(event)",
    ):
        assert fn in app
    assert 'document.body.classList.add("filter-sheet-open")' in app
    assert 'document.body.classList.remove("filter-sheet-open")' in app
    assert 'event.key === "Escape"' in app
    assert 'event.key !== "Tab"' in app
    assert "filtersOpenBtn.focus()" in app

def test_secondary_filters_wait_for_apply_on_all_viewports() -> None:
    app = (ROOT / "frontend" / "app.js").read_text(encoding="utf-8")
    assert "function applyFilterSheet()" in app
    assert 'filtersApplyBtn.addEventListener("click", applyFilterSheet);' in app
    assert 'for (const el of [providerSelect, qualitySelect, durationSelect, ageCheckSelect])' in app
    assert 'el.addEventListener("change", updateFilterCount);' in app

def test_card_thumb_gets_accessible_name_from_title() -> None:
    app = (ROOT / "frontend" / "app.js").read_text(encoding="utf-8")
    assert 'thumb.setAttribute("aria-label", `View ${item.title}`);' in app


def test_preview_failure_is_scoped_to_its_media_frame() -> None:
    app = (ROOT / "frontend" / "app.js").read_text(encoding="utf-8")
    assert 'toggle.closest(".media-frame")?.classList.add("preview-failed");' in app
    assert "failedPreviewIds.add(itemId);" in app
    assert "toggle.hidden = true;" in app


def test_manual_one_active_preview_contract_is_preserved() -> None:
    app = (ROOT / "frontend" / "app.js").read_text(encoding="utf-8")
    start = app[app.index("function startMotionPreview("):app.index("function durationText(")]
    assert "activeMotionPreview?.motion && activeMotionPreview.motion !== motion" in start
    assert "stopMotionPreview(" in start
    assert "IntersectionObserver" not in start
    assert 'source = "manual"' in start
    assert 'source === "hover"' in app
    assert 'new AbortController()' in app
    assert 'controller.signal' in app


def test_explicit_search_state_helpers_exist() -> None:
    app = (ROOT / "frontend" / "app.js").read_text(encoding="utf-8")
    for fn in (
        "function renderSkeletons(",
        "function clearSkeletons()",
        "function renderEmptyState(",
        "function renderErrorState(",
        "function hasActiveFilters()",
    ):
        assert fn in app
    assert 'retry.dataset.action = "retry-search";' in app
    assert 'data-action="clear-filters"' in app


def test_recoverable_live_failure_keeps_cached_results() -> None:
    app = (ROOT / "frontend" / "app.js").read_text(encoding="utf-8")
    refresh = app[app.index("async function refreshLive("):app.index("async function loadMore(")]
    catch_section = refresh[refresh.index("catch"): ]
    assert "resultsEl.replaceChildren()" not in catch_section
    assert "Live sources unavailable" in catch_section


def test_partial_provider_failure_is_surfaced_quietly() -> None:
    app = (ROOT / "frontend" / "app.js").read_text(encoding="utf-8")
    assert "function liveFailureCount(providers)" in app
    assert "liveFailureCount(live.providers)" in app
    assert "live source" in app and "unavailable" in app


def test_load_more_null_page_clears_own_skeletons_without_touching_stale_generation() -> None:
    app = (ROOT / "frontend" / "app.js").read_text(encoding="utf-8")
    load_more = app[app.index("async function loadMore()"):app.index("async function search(")]
    assert "if (generation !== searchGeneration) return;" in load_more
    null_page = load_more[load_more.index("if (!page) {"):load_more.index("prefetchedPage = null;")]
    assert "clearSkeletons();" in null_page
    assert 'moreBtn.textContent = "Show more";' in null_page

def test_frontend_assets_are_v39() -> None:
    html = (ROOT / "frontend" / "index.html").read_text(encoding="utf-8")
    app = (ROOT / "frontend" / "app.js").read_text(encoding="utf-8")
    sw = (ROOT / "frontend" / "sw.js").read_text(encoding="utf-8")
    assert "/styles.css?v=39" in html
    assert "/app.js?v=39" in html
    assert 'register("/sw.js?v=39", { updateViaCache: "none" })' in app
    assert 'const CACHE = "search-shell-v39";' in sw
    assert '"/styles.css?v=39"' in sw
    assert '"/app.js?v=39"' in sw


def test_service_worker_reload_is_guarded() -> None:
    app = (ROOT / "frontend" / "app.js").read_text(encoding="utf-8")
    assert 'const SW_RELOAD_GUARD = "search.swReload.v39";' in app
    controller = app[app.index('navigator.serviceWorker.addEventListener("controllerchange"'):]
    assert "sessionStorage.getItem(SW_RELOAD_GUARD)" in controller
    assert "sessionStorage.setItem(SW_RELOAD_GUARD" in controller
    assert "window.location.reload();" in controller
    assert "window.setTimeout" in controller
    assert "sessionStorage.removeItem(SW_RELOAD_GUARD)" in controller


def test_filter_sheet_initial_focus_is_trapped_in_panel() -> None:
    html = (ROOT / "frontend" / "index.html").read_text(encoding="utf-8")
    app = (ROOT / "frontend" / "app.js").read_text(encoding="utf-8")
    sheet = html[html.index('id="filter-sheet"'):html.index('</div>', html.index('id="filter-sheet"'))]
    assert 'data-filter-close' in sheet
    assert 'tabindex="-1"' in sheet
    trap = app[app.index("function trapFilterSheetFocus(event)"):app.index("const providerMediaPolicies")]
    assert "document.activeElement === filterSheetPanel" in trap
    assert "!filterSheetPanel.contains(document.activeElement)" in trap

def test_premium_body_selector_applies_page_surface() -> None:
    css = (ROOT / "frontend" / "styles.css").read_text(encoding="utf-8")
    assert "bwdy {" not in css
    start = css.index("body {")
    body = css[start:css.index("}", start) + 1]
    assert "margin: 0" in body
    assert "min-height: 100vh" in body
    assert "var(--bg-page)" in body


def test_on_demand_preview_resolution_supports_click_and_hover_no_store() -> None:
    app = (ROOT / "frontend" / "app.js").read_text(encoding="utf-8")
    assert 'policy.preview_resolution_mode === "on_demand"' in app
    assert 'policy.preview_storage_mode === "ephemeral"' in app
    assert "const needsOnDemand =" in app
    assert 'async function resolvePreviewForPlayback(item, { signal } = {})' in app
    assert "/api/preview/" in app
    assert "search.failedPreviewIds.v2" in app
    assert 'cache: "no-store"' in app
    assert 'previewToggle.addEventListener("click", async (event)' in app
    assert 'mediaFrame.addEventListener("pointerenter"' in app


def test_on_demand_preview_frontend_bumps_shell_cache() -> None:
    sw = (ROOT / "frontend" / "sw.js").read_text(encoding="utf-8")
    html = (ROOT / "frontend" / "index.html").read_text(encoding="utf-8")
    assert 'search-shell-v39' in sw
    assert '/app.js?v=39' in sw
    assert '/styles.css?v=39' in sw
    assert 'app.js?v=39' in html
    assert 'styles.css?v=39' in html

def test_premium_polish_removes_dev_badge() -> None:
    html = (ROOT / "frontend" / "index.html").read_text(encoding="utf-8")
    assert '<span class="badge">DEV</span>' not in html


def test_premium_polish_uses_compact_live_status() -> None:
    app = (ROOT / "frontend" / "app.js").read_text(encoding="utf-8")
    assert 'function liveSummary(providers)' in app
    assert 'live source' in app
    assert '(item) => !item.error,' in app
    assert 'parts.push(`${item.provider} ${item.total.toLocaleString()}`)' not in app
    assert 'parts.push(`${item.provider} +${item.fetched}`)' not in app


def test_premium_polish_uses_neutral_age_copy() -> None:
    html = (ROOT / "frontend" / "index.html").read_text(encoding="utf-8")
    app = (ROOT / "frontend" / "app.js").read_text(encoding="utf-8")
    assert 'Any age check' in html
    assert 'Age check required' in html
    assert 'No age check observed' not in html
    assert 'no age check observed' not in app
    assert '? "18+"' in app


def test_premium_polish_reset_is_secondary_action() -> None:
    html = (ROOT / "frontend" / "index.html").read_text(encoding="utf-8")
    css = (ROOT / "frontend" / "styles.css").read_text(encoding="utf-8")
    assert 'id="filters-reset" type="button" class="secondary-action"' in html
    assert '.secondary-action {' in css
    assert 'border: 1px solid var(--line-soft)' in css


def test_premium_polish_duration_copy_is_correct() -> None:
    html = (ROOT / "frontend" / "index.html").read_text(encoding="utf-8")
    assert '10–30 min' in html
    assert '10–0 min' not in html


def test_brandless_shell_uses_segmented_content_control() -> None:
    html = (ROOT / "frontend" / "index.html").read_text(encoding="utf-8")
    app = (ROOT / "frontend" / "app.js").read_text(encoding="utf-8")
    assert "BlackServ" not in html
    assert ">BS<" not in html
    assert 'class="brand"' not in html
    assert '<input id="content-class" type="hidden" value="">' in html
    for value, label in (("", "All"), ("amateur", "Amateur"), ("studio", "Production")):
        assert f'data-content-class="{value}"' in html
        assert f'>{label}</button>' in html
    assert 'const contentClassInput = document.querySelector("#content-class");' in app
    assert 'const contentClassButtons = [...document.querySelectorAll("[data-content-class]")];' in app
    assert "function getContentClassValue()" in app
    assert "function setContentClassValue(value)" in app


def test_segmented_content_state_maps_to_existing_api_values() -> None:
    app = (ROOT / "frontend" / "app.js").read_text(encoding="utf-8")
    assert 'if (getContentClassValue()) params.set("content_class", getContentClassValue());' in app
    assert 'setContentClassValue(params.get("content_class") || "");' in app
    assert '["", "amateur", "studio"].includes(value)' in app
    assert 'button.setAttribute("aria-pressed", String(button.dataset.contentClass === safeValue));' in app


def test_unknown_restored_content_state_fails_closed_to_all() -> None:
    app = (ROOT / "frontend" / "app.js").read_text(encoding="utf-8")
    assert 'const safeValue = ["", "amateur", "studio"].includes(value) ? value : "";' in app


def test_secondary_filters_live_only_in_filter_sheet() -> None:
    html = (ROOT / "frontend" / "index.html").read_text(encoding="utf-8")
    app = (ROOT / "frontend" / "app.js").read_text(encoding="utf-8")
    shell_start = html.index('<section class="search-shell"')
    shell_end = html.index('</section>', shell_start)
    shell = html[shell_start:shell_end]
    assert 'id="provider"' not in shell
    assert 'id="quality"' not in shell
    assert 'id="duration"' not in shell
    assert 'id="age-check"' not in shell
    sheet = html[html.index('id="filter-sheet"'):]
    for hook in ('id="provider"', 'id="quality"', 'id="duration"', 'id="age-check"'):
        assert hook in sheet
    assert 'const desktopSecondaryFilters' not in app
    assert 'const mobileSecondaryFilters' not in app
    assert 'const mobileQuery' not in app


def test_filter_count_tracks_non_default_secondary_filters() -> None:
    html = (ROOT / "frontend" / "index.html").read_text(encoding="utf-8")
    app = (ROOT / "frontend" / "app.js").read_text(encoding="utf-8")
    assert 'id="filter-count"' in html
    assert "function activeSecondaryFilterCount()" in app
    assert "function updateFilterCount()" in app
    assert "[providerSelect, qualitySelect, durationSelect, ageCheckSelect]" in app
    assert 'filterCountEl.hidden = count === 0;' in app
    assert 'filterCountEl.textContent = String(count);' in app


def test_card_template_is_media_first_with_two_metadata_levels() -> None:
    html = (ROOT / "frontend" / "index.html").read_text(encoding="utf-8")
    template = html[html.index('<template id="card-template">'):html.index('</template>')]
    assert 'class="media-frame"' in template
    assert 'class="card-title-row"' in template
    assert 'class="card-meta-primary"' in template
    assert 'class="card-meta-tags"' in template
    assert template.index('class="media-frame"') < template.index('class="card-title-row"')
    assert template.index('class="card-title-row"') < template.index('class="card-meta-primary"')
    assert template.index('class="card-meta-primary"') < template.index('class="card-meta-tags"')


def test_optional_card_metadata_is_hidden_when_empty() -> None:
    app = (ROOT / "frontend" / "app.js").read_text(encoding="utf-8")
    assert "function setOptionalText(node, value)" in app
    assert "node.hidden = !text;" in app
    for selector in (".published", ".views", ".rating", ".content-class", ".studio", ".age-check", ".alternates"):
        assert f'card.querySelector("{selector}")' in app


def test_preview_button_contract_survives_card_redesign() -> None:
    html = (ROOT / "frontend" / "index.html").read_text(encoding="utf-8")
    app = (ROOT / "frontend" / "app.js").read_text(encoding="utf-8")
    assert 'class="preview-toggle"' in html
    assert 'aria-label="Play preview"' in html
    assert 'previewToggle.addEventListener("click"' in app
    assert 'event.stopPropagation();' in app
    preview_block = app[app.index("function startMotionPreview("):app.index("function durationText(")]
    assert "IntersectionObserver" not in preview_block


def test_mobile_content_segment_uses_full_width_second_row() -> None:
    css = (ROOT / "frontend" / "styles.css").read_text(encoding="utf-8")
    mobile = css[css.index("@media (max-width: 680px)"): ]
    assert 'grid-template-areas: "sort filters" "segment segment";' in mobile
    assert '.primary-controls { display: contents; }' in mobile
    assert '#sort { grid-area: sort;' in mobile
    assert '.content-segment {' in mobile
    assert 'grid-area: segment;' in mobile
    assert '.filters-open {' in mobile
    assert 'grid-area: filters;' in mobile
    assert 'white-space: nowrap;' in mobile


def test_result_navigation_saves_and_restores_browse_position() -> None:
    app = (ROOT / "frontend" / "app.js").read_text(encoding="utf-8")
    assert 'const RETURN_POSITION_KEY = "search.returnPosition.v1";' in app
    assert 'function saveBrowsePosition(itemId)' in app
    assert 'function readBrowsePosition()' in app
    assert 'async function restoreBrowsePosition()' in app
    assert 'loadedCount: nextOffset' in app
    assert 'scrollY: window.scrollY' in app
    assert 'card.dataset.itemId = item.id;' in app
    assert 'const outbound = event.target.closest("a.thumb, a.title");' in app
    assert 'saveBrowsePosition(outbound.closest(".card")?.dataset.itemId || "");' in app
    assert 'await restoreBrowsePosition();' in app
    assert 'window.scrollTo({ top: saved.scrollY, left: 0, behavior: "auto" });' in app


def test_scroll_restore_reloads_previous_depth_before_scrolling() -> None:
    app = (ROOT / "frontend" / "app.js").read_text(encoding="utf-8")
    restore = app[app.index("async function restoreBrowsePosition()"):app.index("async function boot()") ]
    assert 'while ((nextOffset < saved.loadedCount || !target) && (localHasMore || liveHasMore))' in restore
    assert 'await loadMore();' in restore
    assert 'const targetSelector = `[data-item-id="${CSS.escape(saved.itemId)}"]`;' in restore
    assert 'target = document.querySelector(targetSelector);' in restore
    assert 'window.scrollTo({ top: saved.scrollY, left: 0, behavior: "auto" });' in restore


def test_instant_back_restore_uses_session_snapshot_before_network() -> None:
    app = (ROOT / "frontend" / "app.js").read_text(encoding="utf-8")
    assert 'const RETURN_SNAPSHOT_LIMIT = 120;' in app
    assert 'let renderedItems = [];' in app
    assert 'function restoreBrowseSnapshot(saved)' in app
    boot = app[app.index("async function boot()"):app.index('if ("scrollRestoration" in window.history)')]
    assert 'const saved = readBrowsePosition();' in boot
    assert 'const snapshotRestored = restoreBrowseSnapshot(saved);' in boot
    assert boot.index('const snapshotRestored = restoreBrowseSnapshot(saved);') < boot.index('await loadProviders();')
    assert 'if (snapshotRestored) {' in boot


def test_snapshot_restore_renders_without_search_skeleton() -> None:
    app = (ROOT / "frontend" / "app.js").read_text(encoding="utf-8")
    restore = app[app.index("function restoreBrowseSnapshot(saved)"):app.index("async function restoreBrowsePosition()")]
    assert 'render(saved.items);' in restore
    assert 'renderSkeletons' not in restore
    assert 'fetchLocal' not in restore
    assert 'window.requestAnimationFrame' in restore
    assert 'sessionStorage.removeItem(RETURN_POSITION_KEY)' in restore


def test_premium_polish_v2_removes_technical_card_copy() -> None:
    app = (ROOT / "frontend" / "app.js").read_text(encoding="utf-8")
    assert 'card.querySelector(".source").textContent = item.provider;' in app
    assert '`✓ ${item.provider}`' not in app
    assert 'item.age_check_status === "required" ? "18+" : ""' in app
    assert '"18+ gate"' not in app


def test_premium_polish_v2_uses_quieter_search_and_card_typography() -> None:
    css = (ROOT / "frontend" / "styles.css").read_text(encoding="utf-8")
    assert "--action-soft:" in css
    assert ".searchbox button {" in css
    search_button = css[css.rindex(".searchbox button {"):css.index("}", css.rindex(".searchbox button {")) + 1]
    assert "background: var(--action-soft);" in search_button
    assert "color: var(--text-primary);" in search_button
    title = css[css.rindex(".title {"):css.index("}", css.rindex(".title {")) + 1]
    assert "font-weight: 650;" in title
    assert "line-height: 1.38;" in title


def test_premium_polish_v2_compacts_status_and_card_rhythm() -> None:
    css = (ROOT / "frontend" / "styles.css").read_text(encoding="utf-8")
    assert ".statusbar {" in css
    status = css[css.rindex(".statusbar {"):css.index("}", css.rindex(".statusbar {")) + 1]
    assert "min-height: 40px;" in status
    assert "padding: 0 2px 10px;" in status
    copy = css[css.rindex(".card-copy {"):css.index("}", css.rindex(".card-copy {")) + 1]
    assert "padding: 9px 2px 0;" in copy
    assert "gap: 5px;" in copy


def test_premium_polish_v2_uses_subtle_media_controls() -> None:
    css = (ROOT / "frontend" / "styles.css").read_text(encoding="utf-8")
    preview = css[css.rindex(".preview-toggle {"):css.index("}", css.rindex(".preview-toggle {")) + 1]
    assert "background: rgba(8,9,11,.52);" in preview
    assert "box-shadow: 0 6px 18px rgba(0,0,0,.18);" in preview
    badge = css[css.rindex(".duration,"):css.index("}", css.rindex(".duration,")) + 1]
    assert "background: rgba(6,7,9,.62);" in badge


def test_back_snapshot_restore_is_single_owner_without_background_rerender() -> None:
    app = (ROOT / "frontend" / "app.js").read_text(encoding="utf-8")
    assert "refreshBrowseSnapshotInBackground" not in app
    restore = app[app.index("function restoreBrowseSnapshot(saved)"):app.index("async function restoreBrowsePosition()")]
    assert 'saved.items.some((item) => item.id === saved.itemId)' in restore
    assert 'window.scrollTo({ top: saved.scrollY, left: 0, behavior: "auto" });' in restore
    assert "scrollIntoView" not in restore
    boot = app[app.index("async function boot()"):app.index('if ("scrollRestoration" in window.history)')]
    assert "refreshBrowseSnapshotInBackground" not in boot


def test_bfcache_return_does_not_run_network_restore() -> None:
    app = (ROOT / "frontend" / "app.js").read_text(encoding="utf-8")
    start = app.index('window.addEventListener("pageshow"')
    end = app.index("boot();", start)
    pageshow = app[start:end]
    assert "if (!event.persisted) return;" in pageshow
    assert "restoreBrowsePosition()" not in pageshow
    assert "loadMore()" not in pageshow
    assert "search(" not in pageshow
    assert "readBrowsePosition()" in pageshow
    assert 'window.scrollTo({ top: saved.scrollY, left: 0, behavior: "auto" });' in pageshow
    assert "sessionStorage.removeItem(RETURN_POSITION_KEY)" not in pageshow


def test_snapshot_restore_refuses_partial_snapshot_missing_clicked_item() -> None:
    app = (ROOT / "frontend" / "app.js").read_text(encoding="utf-8")
    restore = app[app.index("function restoreBrowseSnapshot(saved)"):app.index("async function restoreBrowsePosition()")]
    assert 'if (!saved.items.some((item) => item.id === saved.itemId)) return false;' in restore


def test_manual_search_resets_scroll_but_back_restore_keeps_saved_position() -> None:
    app = (ROOT / "frontend" / "app.js").read_text(encoding="utf-8")
    assert 'async function search({ persist = true, append = false, resetScroll = false } = {})' in app
    search_block = app[app.index("async function search("):app.index("function saveBrowsePosition")]
    assert 'if (resetScroll) window.scrollTo({ top: 0, left: 0, behavior: "auto" });' in search_block
    submit = app[app.index('form.addEventListener("submit"'):app.index('sortSelect.addEventListener("change"')]
    assert 'search({ resetScroll: true });' in submit
    assert 'sortSelect.addEventListener("change", () => search({ resetScroll: true }));' in app
    assert 'search({ persist: false });' in app
    restore = app[app.index("function restoreBrowseSnapshot(saved)"):app.index("async function restoreBrowsePosition()")]
    assert 'window.scrollTo({ top: saved.scrollY, left: 0, behavior: "auto" });' in restore
    assert 'top: 0' not in restore


def test_frontend_cache_v39_markers_are_synchronized() -> None:
    html = (ROOT / "frontend" / "index.html").read_text(encoding="utf-8")
    app = (ROOT / "frontend" / "app.js").read_text(encoding="utf-8")
    sw = (ROOT / "frontend" / "sw.js").read_text(encoding="utf-8")
    assert html.count("?v=39") == 2
    assert 'register("/sw.js?v=39", { updateViaCache: "none" })' in app
    assert 'const SW_RELOAD_GUARD = "search.swReload.v39";' in app
    assert 'const CACHE = "search-shell-v39";' in sw
    assert sw.count("?v=39") == 2
    assert "?v=35" not in html + app + sw
    assert "search-shell-v35" not in sw
    assert "search.swReload.v35" not in app

def test_live_refresh_reuses_initial_local_page_without_refetching_it() -> None:
    app = (ROOT / "frontend" / "app.js").read_text(encoding="utf-8")
    refresh = app[app.index("async function refreshLive("):app.index("async function loadMore(")]
    assert "fetchLocal(payload)" not in refresh
    assert "localData.items" in refresh
    search = app[app.index("async function search("):app.index("function saveBrowsePosition")]
    assert "await refreshLive(payload, generation, data);" in search


def test_first_page_does_not_prefetch_until_live_merge_finishes() -> None:
    app = (ROOT / "frontend" / "app.js").read_text(encoding="utf-8")
    search = app[app.index("async function search("):app.index("function saveBrowsePosition")]
    before_live = search[:search.index("if (shouldRefreshLive) {")]
    assert "startPrefetch(payload, generation);" not in before_live


def test_large_cached_total_is_presented_as_bounded_count() -> None:
    app = (ROOT / "frontend" / "app.js").read_text(encoding="utf-8")
    assert "const CACHED_TOTAL_CAP" not in app
    assert "function formatCachedTotal(total, isCapped = false)" in app
    assert 'return isCapped ? `${total.toLocaleString()}+`' in app
    assert app.count("formatCachedTotal(total, Boolean(data.total_is_capped))") >= 2


def test_hover_preview_abort_does_not_mark_item_failed() -> None:
    app = (ROOT / "frontend" / "app.js").read_text(encoding="utf-8")
    card = app[app.index("function resultCard(item)"):app.index("function renderSkeletons(")]
    assert 'error?.name === "AbortError"' in card
    assert 'hoverPreviewController.abort();' in card
    assert 'startMotionPreview(motion, preview, resolvedPreview, previewToggle, item.id, "hover")' in card


def test_render_collapses_cross_provider_duplicates_into_alternate_sources() -> None:
    app = (ROOT / "frontend" / "app.js").read_text(encoding="utf-8")
    assert "let renderedDuplicateGroups = new Map();" in app
    assert "let visibleResultCount = 0;" in app
    assert "function duplicateResultKey(item)" in app
    assert "function mergeAlternateSources(primary, duplicate)" in app
    render = app[app.index("function render(items"):app.index("function liveSummary(")]
    assert "renderedDuplicateGroups = new Map();" in render
    assert "visibleResultCount = 0;" in render
    assert "const duplicateKey = duplicateResultKey(item);" in render
    assert "const existingGroup = renderedDuplicateGroups.get(duplicateKey);" in render
    assert "mergeAlternateSources(existingGroup.item, item);" in render
    assert "updateAlternateSourceLabel(existingGroup.card, existingGroup.item);" in render
    assert "visibleResultCount += 1;" in render


def test_redtube_thumbnail_failure_uses_on_demand_refresh_route() -> None:
    app = (ROOT / "frontend" / "app.js").read_text(encoding="utf-8")
    card = app[app.index("function resultCard(item)"):app.index("function renderSkeletons(")]
    assert 'item.provider === "redtube"' in card
    assert '/api/thumb/${encodeURIComponent(item.id)}?refresh=true' in card


def test_duplicate_result_key_uses_normalized_title_and_duration_bucket() -> None:
    app = (ROOT / "frontend" / "app.js").read_text(encoding="utf-8")
    start = app.index("function duplicateResultKey(item)")
    end = app.index("function mergeAlternateSources", start)
    block = app[start:end]
    assert '.normalize("NFKC")' in block
    assert "Math.round(item.duration_seconds / 15)" in block
    assert r'replace(/\s+/g, " ")' in block


def test_user_visible_shown_count_uses_visible_cards_not_raw_seen_ids() -> None:
    app = (ROOT / "frontend" / "app.js").read_text(encoding="utf-8")
    assert '${visibleResultCount} shown' in app
    assert '${nextOffset} shown' not in app


def test_browse_auto_loads_near_end_with_show_more_fallback() -> None:
    html = (ROOT / "frontend" / "index.html").read_text(encoding="utf-8")
    app = (ROOT / "frontend" / "app.js").read_text(encoding="utf-8")
    assert 'id="more"' in html
    assert 'function setupAutoLoad()' in app
    assert 'new IntersectionObserver(' in app
    assert 'rootMargin: "900px 0px"' in app
    assert 'autoLoadObserver.observe(moreBtn);' in app
    assert 'if (moreBtn.hidden || moreBtn.disabled) return;' in app
    assert 'loadMore();' in app


def test_initial_state_offers_search_guidance_without_covering_results() -> None:
    html = (ROOT / "frontend" / "index.html").read_text(encoding="utf-8")
    app = (ROOT / "frontend" / "app.js").read_text(encoding="utf-8")
    css = (ROOT / "frontend" / "styles.css").read_text(encoding="utf-8")
    assert 'id="welcome"' in html
    assert 'data-suggested-query="4k"' in html
    assert 'const welcomeEl = document.querySelector("#welcome");' in app
    assert 'welcomeEl.hidden = true;' in app
    assert 'welcomeEl.hidden = false;' in app
    assert 'welcomeEl.addEventListener("click"' in app
    assert '.welcome {' in css
    assert 'moreBtn.addEventListener("click", loadMore);' in app


def test_preview_contract_does_not_use_intersection_observer_for_playback() -> None:
    app = (ROOT / "frontend" / "app.js").read_text(encoding="utf-8")
    preview = app[app.index("function startMotionPreview("):app.index("function durationText(")]
    assert "IntersectionObserver" not in preview


def test_premium_v3_uses_four_columns_on_wide_desktop() -> None:
    css = (ROOT / "frontend" / "styles.css").read_text(encoding="utf-8")
    assert "@media (min-width: 1240px)" in css
    wide = css[css.index("@media (min-width: 1240px)"):]
    assert ".grid { grid-template-columns: repeat(4, minmax(0, 1fr)); }" in wide


def test_premium_v3_adds_provider_badge_to_media() -> None:
    html = (ROOT / "frontend" / "index.html").read_text(encoding="utf-8")
    app = (ROOT / "frontend" / "app.js").read_text(encoding="utf-8")
    css = (ROOT / "frontend" / "styles.css").read_text(encoding="utf-8")
    assert 'class="media-provider"' in html
    assert 'card.querySelector(".media-provider").textContent = item.provider;' in app
    assert ".media-provider {" in css
    assert "backdrop-filter: blur(" in css[css.index(".media-provider {"):css.index("}", css.index(".media-provider {")) + 1]


def test_mobile_sticky_compacts_when_scrolling_down_and_expands_on_up() -> None:
    app = (ROOT / "frontend" / "app.js").read_text(encoding="utf-8")
    css = (ROOT / "frontend" / "styles.css").read_text(encoding="utf-8")
    assert 'const mobileStickyMedia = window.matchMedia("(max-width: 680px)");' in app
    assert "function updateMobileStickyDensity()" in app
    assert 'searchShellEl.classList.add("is-compact")' in app
    assert 'searchShellEl.classList.remove("is-compact")' in app
    assert 'window.addEventListener("scroll"' in app
    assert 'searchShellEl.addEventListener("focusin"' in app
    mobile = css[css.rindex("@media (max-width: 680px)"):]
    assert ".search-shell.is-compact" in mobile
    assert ".search-shell.is-compact .control-row" in mobile
    assert "display: none" in mobile
