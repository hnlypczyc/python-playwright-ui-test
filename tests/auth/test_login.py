from __future__ import annotations

import pytest

from pages.auth.login_page import LoginPage
from pages.dashboard.dashboard_page import DashboardPage


@pytest.mark.auth
@pytest.mark.smoke
def test_login_page_displayed(page, runtime_config, test_data):
    login_page = LoginPage(page)

    login_page.open_login_page(runtime_config.base_url)
    login_page.assert_loaded()
    assert test_data == {}


@pytest.mark.auth
@pytest.mark.smoke
def test_valid_login(page, runtime_config, test_data):
    login_page = LoginPage(page)
    dashboard_page = DashboardPage(page)

    login_page.open_login_page(runtime_config.base_url)
    page.pause()
    login_page.login(
        test_data.get("username", runtime_config.credentials.username),
        test_data.get("password", runtime_config.credentials.password),
    )
    dashboard_page.assert_loaded()


@pytest.mark.auth
@pytest.mark.regression
def test_invalid_login(page, runtime_config, test_data):
    login_page = LoginPage(page)

    login_page.open_login_page(runtime_config.base_url)
    login_page.login(
        test_data.get("username", "invalid_user"),
        test_data.get("password", "invalid_password"),
    )

    assert login_page.get_error_message() == test_data.get("expected_error", "Invalid credentials")
