"""Command-line interface and main entrypoint for NDHU Course Rush.

Usage:
    uv run ndhu-course-rush
    uv run python main.py
"""

from __future__ import annotations

import argparse
import logging
import sys
import time
from collections.abc import Sequence
from datetime import datetime

from playwright.sync_api import Page

from ndhu_course_rush.config import AppConfig, load_config, setup_logging
from ndhu_course_rush.domain.models import Course
from ndhu_course_rush.services import (
    create_browser_session,
    execute_course_selection,
    perform_login,
    query_and_parse_courses,
)

logger = logging.getLogger(__name__)


def build_parser() -> argparse.ArgumentParser:
    """Construct command-line argument parser.

    Returns:
        Configured ArgumentParser instance.
    """
    parser = argparse.ArgumentParser(description="NDHU Course Rush Automation & Inspection System")
    parser.add_argument("--headless", action="store_true", help="Run browser in headless mode")
    parser.add_argument(
        "--query-only", action="store_true", help="Only query and export course info without selecting"
    )
    parser.add_argument(
        "--non-interactive", action="store_true", help="Do not wait for user input at completion"
    )
    parser.add_argument("--md-file", default="courses_info.md", help="Markdown file for course priorities")
    parser.add_argument(
        "--start-at",
        default=None,
        help="Scheduled local time (HH:MM or HH:MM:SS) to wait before starting selection",
    )
    return parser


def _current_time() -> datetime:
    """Return current local datetime.

    Returns:
        Current naive local datetime.
    """
    return datetime.now()


def _parse_start_time(raw: str, now: datetime | None = None) -> datetime:
    """Parse HH:MM or HH:MM:SS string into today's target datetime.

    Args:
        raw: Time string in HH:MM or HH:MM:SS format.
        now: Reference local datetime (defaults to current time).

    Returns:
        Target datetime on the same date as `now`.

    Raises:
        ValueError: If `raw` does not match HH:MM or HH:MM:SS.
    """
    ref = now or _current_time()
    text = raw.strip()
    for fmt in ("%H:%M:%S", "%H:%M"):
        try:
            parsed = datetime.strptime(text, fmt)
            return ref.replace(hour=parsed.hour, minute=parsed.minute, second=parsed.second, microsecond=0)
        except ValueError:
            logger.debug("Time format %s did not match %s", fmt, text)
            continue
    raise ValueError(f"Invalid --start-at time '{raw}'; expected HH:MM or HH:MM:SS")


def _wait_until_target_time(target: datetime) -> None:
    """Wait until the local clock reaches the scheduled target time.

    Args:
        target: Target local datetime to start course selection.
    """
    remaining = (target - _current_time()).total_seconds()
    if remaining <= 0:
        logger.info(
            "Scheduled start time %s already reached; starting immediately",
            target.strftime("%H:%M:%S"),
        )
        return

    print(f"⏳ 已就緒！將於 {target.strftime('%H:%M:%S')} 自動開始搶課（剩餘 {remaining:.1f} 秒）...")
    logger.info("Waiting %.2fs until scheduled start time %s", remaining, target.strftime("%H:%M:%S"))
    while True:
        now = _current_time()
        remaining = (target - now).total_seconds()
        if remaining <= 0:
            print(f"🚀 時間到（{now.strftime('%H:%M:%S.%f')[:-3]}），立即開始搶課！")
            break
        step = min(remaining, 0.5) if remaining > 1.0 else min(remaining, 0.05)
        time.sleep(step)


def _validate_credentials(config: AppConfig) -> bool:
    """Check that student credentials are provided.

    Args:
        config: Application configuration.

    Returns:
        True if username and password are non-empty.
    """
    if not config.ndhu_username or not config.ndhu_password:
        print("❌ 錯誤：未找到學號 (NDHU_USERNAME) 或密碼 (NDHU_PASSWORD) 設定。")
        print("請建立 .env 檔案（參考 .env.example）填入帳號與密碼。")
        return False
    return True


def _wait_and_select(
    page: Page,
    alert_box: dict[str, str | None],
    courses: Sequence[Course],
    start_target: datetime | None,
) -> None:
    """Wait for scheduled time if configured and execute course selection.

    Args:
        page: Playwright Page instance.
        alert_box: Shared dict for native dialog interception.
        courses: Parsed list of pre-scheduled courses.
        start_target: Optional scheduled local datetime.
    """
    if start_target is not None:
        _wait_until_target_time(start_target)
    execute_course_selection(page, alert_box, courses)


def _run_workflow(
    config: AppConfig,
    args: argparse.Namespace,
    start_target: datetime | None = None,
) -> int:
    """Execute the core browser workflow.

    Args:
        config: Application configuration.
        args: Parsed command-line arguments.
        start_target: Optional scheduled local datetime to wait for before selection.

    Returns:
        Exit code (0 on success, 1 on failure).
    """
    logger.info("Starting browser automation session (headless=%s)", args.headless)
    try:
        with create_browser_session(headless=args.headless) as (page, alert_box, _browser):
            # 1. 登入系統
            perform_login(page, config.login_url, config.ndhu_username, config.ndhu_password)

            # 2. 查詢預排課程並生成 markdown
            courses = query_and_parse_courses(page, alert_box, md_filename=args.md_file)
            print(f"✅ 成功查詢並載入 {len(courses)} 門預排課程。")

            # 3. 執行加選互動與點擊
            if courses and not args.query_only:
                _wait_and_select(page, alert_box, courses, start_target)

            if not args.non_interactive:
                print("\n=============================================")
                input("所有自動化步驟已完成！按 Enter 鍵關閉瀏覽器...")
                print("=============================================")
        return 0
    except Exception as exc:
        logger.exception("Web automation failed: %s", exc)
        print(f"☠️ 執行過程中發生錯誤: {type(exc).__name__} - {exc}")
        return 1


def main(argv: list[str] | None = None) -> int:
    """Main CLI entrypoint.

    Args:
        argv: Command-line arguments; defaults to sys.argv[1:].

    Returns:
        Process exit code.
    """
    parser = build_parser()
    args = parser.parse_args(argv)
    config = load_config()
    setup_logging(config.log_level, config.logs_dir if config.log_to_file else None)
    logger.info("ndhu-course-rush started (env=%s)", config.app_env)

    if not _validate_credentials(config):
        return 1

    start_target: datetime | None = None
    if args.start_at:
        try:
            start_target = _parse_start_time(args.start_at)
        except ValueError as exc:
            logger.warning("Invalid --start-at argument: %s", exc)
            print(f"❌ 錯誤：{exc}")
            return 1

    return _run_workflow(config, args, start_target=start_target)


if __name__ == "__main__":
    sys.exit(main())
