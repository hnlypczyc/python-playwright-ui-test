from __future__ import annotations

import pytest

from pages.auth.login_page import LoginPage
from pages.dashboard.dashboard_page import DashboardPage


@pytest.mark.dashboard
@pytest.mark.regression
def test_dashboard_load_after_login(page, runtime_config, test_data):
    login_page = LoginPage(page)
    dashboard_page = DashboardPage(page)

    login_page.open_login_page(runtime_config.base_url)
    login_page.login(
        test_data.get("username", runtime_config.credentials.username),
        test_data.get("password", runtime_config.credentials.password),
    )
    page.pause()
    dashboard_page.assert_loaded()
