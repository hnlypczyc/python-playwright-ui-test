from __future__ import annotations

import re

from playwright.sync_api import Page, expect


def assert_url_contains(page: Page, expected_fragment: str) -> None:
    expect(page).to_have_url(re.compile(f".*{re.escape(expected_fragment)}.*"))
