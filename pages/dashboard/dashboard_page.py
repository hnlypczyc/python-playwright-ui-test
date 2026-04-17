from __future__ import annotations

import re

from playwright.sync_api import expect

from pages.base_page import BasePage
from pages.common.components import UserDropdownComponent


class DashboardPage(BasePage):
    DASHBOARD_TITLE = "h6:has-text('Dashboard')"

    def assert_loaded(self) -> None:
        expect(self.page.locator(self.DASHBOARD_TITLE)).to_be_visible(timeout=15000)
        expect(self.page).to_have_url(re.compile(r".*/dashboard.*"), timeout=15000)

    def logout(self) -> None:
        UserDropdownComponent(self.page).logout()
