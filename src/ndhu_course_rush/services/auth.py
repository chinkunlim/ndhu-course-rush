"""Authentication and post-login modal dismissal logic."""

from __future__ import annotations

import logging

from playwright.sync_api import Page
from playwright.sync_api import TimeoutError as PlaywrightTimeoutError

logger = logging.getLogger(__name__)

LOGIN_BUTTON_SELECTORS: tuple[str, ...] = (
    "#ContentPlaceHolder1_BtnLoginNew",
    "#ContentPlaceHolder1_BtnLogin",
)


def _click_login_button(page: Page) -> str:
    """Click the first visible login button among known NDHU selectors.

    Args:
        page: Playwright Page instance.

    Returns:
        The selector string of the button that was clicked.

    Raises:
        RuntimeError: If none of the known login buttons are visible.
    """
    for selector in LOGIN_BUTTON_SELECTORS:
        button = page.locator(selector)
        if button.count() > 0 and button.is_visible():
            logger.info("Clicking visible login button: %s", selector)
            button.click()
            return selector

    raise RuntimeError("No visible login button found on NDHU login page")


def _dismiss_survey_modal(page: Page) -> None:
    """Dismiss teaching evaluation survey modal if it appears after login.

    Args:
        page: Playwright Page instance.
    """
    try:
        modal_btn = page.locator("div[aria-describedby='evalModal'] button:has-text('取消')")
        modal_btn.wait_for(state="visible", timeout=5000)
        modal_btn.click()
        logger.info("Dismissed teaching evaluation modal")
    except PlaywrightTimeoutError:
        logger.debug("No survey modal detected")


def perform_login(page: Page, login_url: str, username: str, password: str) -> bool:
    """Navigate to NDHU login page, submit credentials, and dismiss modals.

    Args:
        page: Playwright Page instance.
        login_url: Course selection system login URL.
        username: Student ID username.
        password: Password for account.

    Returns:
        True if login submission and navigation completed.
    """
    logger.info("Navigating to login page: %s (user=%s)", login_url, username)
    page.goto(login_url)

    # Fill credentials and submit via whichever login button is currently active
    page.locator("#ContentPlaceHolder1_ed_StudNo").fill(username)
    page.locator("#ContentPlaceHolder1_ed_pass").fill(password)
    _click_login_button(page)

    logger.info("Handling post-login dialogs and waiting for main page")
    _dismiss_survey_modal(page)
    page.wait_for_load_state("networkidle")
    logger.info("Login confirmed, navigation complete")
    return True
