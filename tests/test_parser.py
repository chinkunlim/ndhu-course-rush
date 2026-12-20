"""Tests for Markdown parsing and priority extraction."""

from __future__ import annotations

import os
import tempfile
import unittest
from unittest import mock

from ndhu_course_rush.services.parser import (
    parse_markdown_priorities,
    query_and_parse_courses,
    write_courses_markdown,
)

SAMPLE_MD = """# 預排課程與人數清單

> 說明文字...

| 搶課順序 | 原編號 | 課程代碼 | 限修人數 | 已選人數 | 剩餘空位 | 課程名稱 |
| :---: | :---: | :--- | :---: | :---: | :---: | :--- |
| 0 | **0** | `CP__30000` | 30 | 19 | **11** | 團體諮商 |
| 2 | **1** | `CP__30210` | 60 | 13 | **47** | 心理學研究法 |
|   | **2** | `CP__31000` | 60 | 9 | **51** | 生涯諮商 |
| 1 | **3** | `CP__33400` | 60 | 16 | **44** | 親師合作 |
"""


class ParserTest(unittest.TestCase):
    """Test markdown course generation and priority parsing."""

    def test_parse_markdown_priorities(self) -> None:
        """Verify parsing and sorting of user priorities from Markdown table."""
        with tempfile.NamedTemporaryFile("w+", encoding="utf-8", delete=False) as f:
            f.write(SAMPLE_MD)
            tmp_name = f.name

        try:
            priorities = parse_markdown_priorities(tmp_name)
            self.assertEqual(len(priorities), 3)
            # Should be sorted: priority 0 (index 0), priority 1 (index 3), priority 2 (index 1)
            self.assertEqual(priorities[0], {"priority": 0, "index": 0})
            self.assertEqual(priorities[1], {"priority": 1, "index": 3})
            self.assertEqual(priorities[2], {"priority": 2, "index": 1})
        finally:
            if os.path.exists(tmp_name):
                os.remove(tmp_name)

    def test_write_courses_markdown(self) -> None:
        """Verify writing course data into markdown format."""
        dummy_data = [
            {
                "index": 0,
                "code": "TEST_101",
                "name": "測試課程",
                "limit": 50,
                "enrolled": 20,
                "remaining": 30,
            }
        ]
        with tempfile.NamedTemporaryFile("w+", encoding="utf-8", delete=False) as f:
            tmp_name = f.name

        try:
            write_courses_markdown(dummy_data, tmp_name)
            with open(tmp_name, encoding="utf-8") as f:
                content = f.read()
            self.assertIn("TEST_101", content)
            self.assertIn("測試課程", content)
            self.assertIn("搶課順序", content)
        finally:
            if os.path.exists(tmp_name):
                os.remove(tmp_name)

    def test_write_courses_markdown_preserves_existing_priorities(self) -> None:
        """Verify existing course priorities are preserved when markdown is regenerated."""
        dummy_data = [
            {
                "index": 0,
                "code": "TEST_101",
                "name": "測試課程",
                "limit": 50,
                "enrolled": 25,
                "remaining": 25,
            }
        ]
        with tempfile.NamedTemporaryFile("w+", encoding="utf-8", delete=False) as f:
            f.write(
                "| 搶課順序 | 原編號 | 課程代碼 | 限修人數 | 已選人數 | 剩餘空位 | 課程名稱 |\n"
                "| :---: | :---: | :--- | :---: | :---: | :---: | :--- |\n"
                "| 2 | **0** | `TEST_101` | 50 | 20 | **30** | 測試課程 |\n"
            )
            tmp_name = f.name

        try:
            write_courses_markdown(dummy_data, tmp_name)
            priorities = parse_markdown_priorities(tmp_name)
            self.assertEqual(priorities, [{"priority": 2, "index": 0}])
        finally:
            if os.path.exists(tmp_name):
                os.remove(tmp_name)

    def test_query_and_parse_courses_waits_for_postback_and_course_rows(self) -> None:
        """Verify query_and_parse_courses waits for POST response and queries course rows."""
        page = mock.MagicMock()
        table = mock.MagicMock()
        row_locator = mock.MagicMock()
        row_locator.count.return_value = 0

        def route_locator(selector: str) -> mock.MagicMock:
            if selector == "#ContentPlaceHolder1_grd_subjs":
                return table
            if selector == "#ContentPlaceHolder1_grd_subjs tr:has(td:nth-child(2) a)":
                return row_locator
            return mock.MagicMock()

        page.locator.side_effect = route_locator
        table.locator.return_value = row_locator

        with tempfile.NamedTemporaryFile("w+", encoding="utf-8", delete=False) as f:
            tmp_name = f.name

        try:
            courses = query_and_parse_courses(page, {"text": None}, md_filename=tmp_name)
            self.assertEqual(courses, [])
            page.expect_response.assert_called_once()
            table.locator.assert_called_with("tr:has(td:nth-child(2) a)")
        finally:
            if os.path.exists(tmp_name):
                os.remove(tmp_name)


if __name__ == "__main__":
    unittest.main()
