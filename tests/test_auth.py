"""Unit tests for authentication service login button selection."""

from __future__ import annotations

import unittest
from unittest import mock

from playwright.sync_api import TimeoutError as PlaywrightTimeoutError

from ndhu_course_rush.services.auth import perform_login


class _FakeLocator:
    """Minimal Playwright Locator stub for offline auth tests."""

    def __init__(self, *, count: int = 1, visible: bool = False, modal_timeout: bool = False) -> None:
        """Initialize fake locator state.

        Args:
            count: Number of matching DOM elements.
            visible: Whether the first matching element is visible.
            modal_timeout: Whether wait_for should raise PlaywrightTimeoutError.
        """
        self._count = count
        self._visible = visible
        self._modal_timeout = modal_timeout
        self.filled_values: list[str] = []
        self.clicked = False

    def count(self) -> int:
        """Return matching element count.

        Returns:
            Number of elements.
        """
        return self._count

    def is_visible(self) -> bool:
        """Return whether element is visible.

        Returns:
            Visibility state.
        """
        return self._visible

    def fill(self, value: str) -> None:
        """Record filled input value.

        Args:
            value: Text value to fill.
        """
        self.filled_values.append(value)

    def click(self) -> None:
        """Record click action or raise if element is not visible."""
        if not self._visible:
            raise PlaywrightTimeoutError("Element is not visible")
        self.clicked = True

    def wait_for(self, state: str = "visible", timeout: int = 5000) -> None:
        """Simulate waiting for element visibility.

        Args:
            state: Target element state.
            timeout: Timeout in milliseconds.
        """
        _ = (state, timeout)
        if self._modal_timeout:
            raise PlaywrightTimeoutError("Modal not shown")


class AuthServiceTest(unittest.TestCase):
    """Test login workflow across visible login button variants."""

    def _make_page(self, locators: dict[str, _FakeLocator]) -> mock.MagicMock:
        """Create a mock Playwright Page routing selectors to fake locators.

        Args:
            locators: Mapping from selector string to fake locator.

        Returns:
            Configured MagicMock page object.
        """
        page = mock.MagicMock()
        page.locator.side_effect = lambda selector: locators[selector]
        return page

    def test_perform_login_uses_visible_btn_login_when_btn_login_new_hidden(self) -> None:
        """Click #ContentPlaceHolder1_BtnLogin when BtnLoginNew is hidden."""
        btn_new = _FakeLocator(count=1, visible=False)
        btn_old = _FakeLocator(count=1, visible=True)
        locators = {
            "#ContentPlaceHolder1_ed_StudNo": _FakeLocator(visible=True),
            "#ContentPlaceHolder1_ed_pass": _FakeLocator(visible=True),
            "#ContentPlaceHolder1_BtnLoginNew": btn_new,
            "#ContentPlaceHolder1_BtnLogin": btn_old,
            "div[aria-describedby='evalModal'] button:has-text('取消')": _FakeLocator(modal_timeout=True),
        }
        page = self._make_page(locators)

        result = perform_login(page, "https://example.invalid/login", "411383000", "secret")

        self.assertTrue(result)
        self.assertEqual(locators["#ContentPlaceHolder1_ed_StudNo"].filled_values, ["411383000"])
        self.assertEqual(locators["#ContentPlaceHolder1_ed_pass"].filled_values, ["secret"])
        self.assertFalse(btn_new.clicked)
        self.assertTrue(btn_old.clicked)

    def test_perform_login_uses_btn_login_new_when_visible(self) -> None:
        """Click #ContentPlaceHolder1_BtnLoginNew when it is visible."""
        btn_new = _FakeLocator(count=1, visible=True)
        btn_old = _FakeLocator(count=1, visible=False)
        locators = {
            "#ContentPlaceHolder1_ed_StudNo": _FakeLocator(visible=True),
            "#ContentPlaceHolder1_ed_pass": _FakeLocator(visible=True),
            "#ContentPlaceHolder1_BtnLoginNew": btn_new,
            "#ContentPlaceHolder1_BtnLogin": btn_old,
            "div[aria-describedby='evalModal'] button:has-text('取消')": _FakeLocator(modal_timeout=True),
        }
        page = self._make_page(locators)

        result = perform_login(page, "https://example.invalid/login", "411383000", "secret")

        self.assertTrue(result)
        self.assertTrue(btn_new.clicked)
        self.assertFalse(btn_old.clicked)

    def test_perform_login_raises_when_no_login_button_visible(self) -> None:
        """Raise RuntimeError when no supported login button is visible."""
        locators = {
            "#ContentPlaceHolder1_ed_StudNo": _FakeLocator(visible=True),
            "#ContentPlaceHolder1_ed_pass": _FakeLocator(visible=True),
            "#ContentPlaceHolder1_BtnLoginNew": _FakeLocator(count=1, visible=False),
            "#ContentPlaceHolder1_BtnLogin": _FakeLocator(count=1, visible=False),
        }
        page = self._make_page(locators)

        with self.assertRaises(RuntimeError):
            perform_login(page, "https://example.invalid/login", "411383000", "secret")


if __name__ == "__main__":
    unittest.main()
