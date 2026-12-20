"""Unit tests for the CLI entrypoint."""

from __future__ import annotations

import io
import os
import unittest
from contextlib import redirect_stdout
from datetime import datetime
from unittest import mock

from ndhu_course_rush.config.settings import AppConfig
from ndhu_course_rush.entrypoints.cli import (
    _parse_start_time,
    _validate_credentials,
    _wait_until_target_time,
    build_parser,
    main,
)


class CliEntrypointTest(unittest.TestCase):
    """Test CLI argument parsing and validation logic."""

    def test_build_parser_defaults(self) -> None:
        """Parser sets default flags properly."""
        parser = build_parser()
        args = parser.parse_args([])
        self.assertFalse(args.headless)
        self.assertFalse(args.query_only)
        self.assertFalse(args.non_interactive)
        self.assertEqual(args.md_file, "courses_info.md")
        self.assertIsNone(args.start_at)

    def test_build_parser_start_at(self) -> None:
        """Parser accepts --start-at argument."""
        parser = build_parser()
        args = parser.parse_args(["--start-at", "12:30:00"])
        self.assertEqual(args.start_at, "12:30:00")

    def test_parse_start_time_formats(self) -> None:
        """_parse_start_time parses HH:MM and HH:MM:SS for today's date."""
        now = datetime(2026, 12, 16, 12, 25, 0)
        self.assertEqual(_parse_start_time("12:30", now=now), datetime(2026, 12, 16, 12, 30, 0))
        self.assertEqual(_parse_start_time("12:30:05", now=now), datetime(2026, 12, 16, 12, 30, 5))
        with self.assertRaises(ValueError):
            _parse_start_time("invalid", now=now)

    def test_wait_until_target_time_sleeps_until_deadline(self) -> None:
        """_wait_until_target_time sleeps until target time is reached."""
        t0 = datetime(2026, 12, 16, 12, 29, 58)
        t1 = datetime(2026, 12, 16, 12, 30, 0)
        target = datetime(2026, 12, 16, 12, 30, 0)
        out = io.StringIO()
        with (
            mock.patch("ndhu_course_rush.entrypoints.cli._current_time", side_effect=[t0, t0, t1]),
            mock.patch("ndhu_course_rush.entrypoints.cli.time.sleep") as mock_sleep,
            redirect_stdout(out),
        ):
            _wait_until_target_time(target)
        mock_sleep.assert_called_once()
        self.assertIn("12:30:00", out.getvalue())

    def test_validate_credentials_missing(self) -> None:
        """Missing credentials returns False."""
        cfg = AppConfig(ndhu_username="", ndhu_password="")
        out = io.StringIO()
        with redirect_stdout(out):
            valid = _validate_credentials(cfg)
        self.assertFalse(valid)
        self.assertIn("未找到學號", out.getvalue())

    def test_validate_credentials_present(self) -> None:
        """Present credentials returns True."""
        cfg = AppConfig(ndhu_username="411383000", ndhu_password="secret_password")
        self.assertTrue(_validate_credentials(cfg))

    def test_main_exits_when_no_credentials(self) -> None:
        """Main exits with error code 1 when credentials missing."""
        out = io.StringIO()
        env_overrides = {"NDHU_USERNAME": "", "NDHU_PASSWORD": "", "LOG_TO_FILE": "false"}
        with mock.patch.dict(os.environ, env_overrides, clear=True), redirect_stdout(out):
            code = main([])
        self.assertEqual(code, 1)


if __name__ == "__main__":
    unittest.main()
