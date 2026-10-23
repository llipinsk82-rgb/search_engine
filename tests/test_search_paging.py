from __future__ import annotations

import unittest
from backend.models import SearchItem
from backend.search import _collapse, _slice_page, search_all
from backend.models import SearchRequest
from backend.providers.sitemap import SitemapProvider
from unittest.mock import patch
import asyncio
from pydantic import ValidationError


def item(item_id: str, title: str, duration: int = 60) -> SearchItem:
    return SearchItem(
        id=item_id,
        provider="sample",
        title=title,
        url=f"https://example.com/{item_id}",
        duration_seconds=duration,
        quality="1080p",
        score=1.0,
    )


class SearchPagingTests(unittest.TestCase):
    def test_large_offset_is_accepted(self) -> None:
        self.assertEqual(SearchRequest(offset=5001).offset, 5001)

    def test_offset_above_sqlite_integer_range_is_rejected(self) -> None:
        with self.assertRaises(ValidationError):
            SearchRequest(offset=2**63)

    def test_indexed_page_is_not_limited_by_candidate_window(self) -> None:
        rows = [item(str(index), f"Unique item {index}") for index in range(150)]
        def page_from_index(*args, **kwargs):
            self.assertEqual(kwargs["offset"], 100)
            return rows[100:100 + kwargs["limit"]]
        with patch("backend.search.search_items", side_effect=page_from_index):
            with patch("backend.search.indexed_providers", return_value=["sample"]), patch(
                "backend.search.count_search_items", return_value=150
            ):
                page, _, has_more, total = asyncio.run(search_all("", offset=100, limit=20))
        self.assertEqual(len(page), 20)
        self.assertTrue(has_more)
        self.assertEqual(total, 150)

    def test_missing_indexed_provider_does_not_start_live_crawl(self) -> None:
        with patch("backend.search.indexed_providers", return_value=["indexed"]), patch(
            "backend.search.search_items", return_value=[]
        ), patch("backend.search.count_search_items", return_value=0):
            page, providers, has_more, total = asyncio.run(search_all("word", provider="other"))

        self.assertEqual(page, [])
        self.assertEqual(providers, [])
        self.assertFalse(has_more)
        self.assertEqual(total, 0)

    def test_empty_production_index_does_not_crawl_on_search(self) -> None:
        with patch("backend.search.indexed_providers", return_value=[]), patch(
            "backend.search.search_items", return_value=[]
        ), patch(
            "backend.search.count_search_items", return_value=0
        ):
            page, providers, has_more, total = asyncio.run(search_all("word"))

        self.assertEqual((page, providers, has_more, total), ([], [], False, 0))
    def test_slice_page_reports_more_results(self) -> None:
        rows = [item(str(index), f"Item {index}") for index in range(5)]

        page, has_more = _slice_page(rows, offset=2, limit=2)

        self.assertEqual([row.id for row in page], ["2", "3"])
        self.assertTrue(has_more)

    def test_last_page_has_no_more_results(self) -> None:
        rows = [item(str(index), f"Item {index}") for index in range(5)]

        page, has_more = _slice_page(rows, offset=4, limit=2)

        self.assertEqual([row.id for row in page], ["4"])
        self.assertFalse(has_more)

    def test_duplicates_are_collapsed_before_page_slice(self) -> None:
        rows = [
            item("a1", "Same title", 120),
            item("a2", "Same title", 121),
            item("b", "Different title", 90),
        ]

        collapsed = _collapse(rows, 10)
        page, has_more = _slice_page(collapsed, offset=0, limit=2)

        self.assertEqual(len(collapsed), 2)
        self.assertEqual(len(page), 2)
        self.assertFalse(has_more)
        self.assertEqual(len(page[0].alternate_sources), 1)


if __name__ == "__main__":
    unittest.main()
