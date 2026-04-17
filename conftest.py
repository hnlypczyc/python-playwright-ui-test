from __future__ import annotations

import allure
import pytest
from playwright.sync_api import sync_playwright

from config.settings import RuntimeConfig, load_runtime_config
from pages.auth.login_page import LoginPage
from utils.browser_factory import create_browser_context, launch_browser
from utils.data_loader import load_case_data
from utils.logger import get_logger
from utils.path_helper import (
    SCREENSHOTS_DIR,
    TRACES_DIR,
    VIDEOS_DIR,
    build_artifact_path,
    ensure_runtime_directories,
)


pytest_plugins = ("hooks.pytest_hooks",)
logger = get_logger(__name__)


def pytest_addoption(parser: pytest.Parser) -> None:
    group = parser.getgroup("ui-automation")
    group.addoption("--ui-env", action="store", default=None, help="Target environment, e.g. demo")
    group.addoption("--ui-browser", action="store", default=None, help="Browser: chromium/firefox/webkit")
    group.addoption("--ui-headless", action="store", default=None, help="Run in headless mode")
    group.addoption("--ui-base-url", action="store", default=None, help="Override base url")
    group.addoption("--ui-slowmo", action="store", default=None, help="Playwright slow_mo in ms")
    group.addoption("--ui-timeout", action="store", default=None, help="Action timeout in ms")
    group.addoption("--ui-navigation-timeout", action="store", default=None, help="Navigation timeout in ms")
    group.addoption("--ui-retries", action="store", default=None, help="Case retry count")
    group.addoption("--ui-workers", action="store", default=None, help="Recommended xdist worker count")
    group.addoption("--ui-trace", action="store", default=None, help="Enable Playwright trace collection")
    group.addoption("--ui-video", action="store", default=None, help="Enable video recording")
    group.addoption("--ui-screenshot", action="store", default=None, help="Screenshot policy")


def pytest_configure(config: pytest.Config) -> None:
    config.addinivalue_line("markers", "smoke: Core smoke coverage.")
    config.addinivalue_line("markers", "regression: Regression coverage.")
    config.addinivalue_line("markers", "auth: Authentication-related tests.")
    config.addinivalue_line("markers", "dashboard: Dashboard-related tests.")


@pytest.fixture(scope="session")
def runtime_config(pytestconfig: pytest.Config) -> RuntimeConfig:
    ensure_runtime_directories()
    config = load_runtime_config(pytestconfig)
    logger.info(
        "Loaded runtime config | env=%s browser=%s headless=%s",
        config.env,
        config.browser,
        config.headless,
    )
    return config


@pytest.fixture(scope="session")
def playwright_instance():
    instance = sync_playwright().start()
    yield instance
    instance.stop()


@pytest.fixture(scope="session")
def playwright_browser(playwright_instance, runtime_config: RuntimeConfig):
    browser = launch_browser(playwright_instance, runtime_config)
    yield browser
    browser.close()


@pytest.fixture()
def browser_context(request: pytest.FixtureRequest, playwright_browser, runtime_config: RuntimeConfig):
    context = create_browser_context(
        playwright_browser,
        runtime_config,
        video_dir=str(VIDEOS_DIR) if runtime_config.record_video else None,
    )
    trace_path = build_artifact_path(TRACES_DIR, request.node.nodeid, ".zip", runtime_config.browser)

    if runtime_config.record_trace:
        context.tracing.start(screenshots=True, snapshots=True, sources=True)

    yield context

    if runtime_config.record_trace:
        context.tracing.stop(path=str(trace_path))
        if getattr(request.node, "rep_call", None) and request.node.rep_call.failed:
            allure.attach.file(str(trace_path), name="trace", attachment_type="application/zip")
        elif trace_path.exists() and not runtime_config.keep_passed_artifacts:
            trace_path.unlink()

    context.close()


@pytest.fixture()
def page(request: pytest.FixtureRequest, browser_context, runtime_config: RuntimeConfig):
    ui_page = browser_context.new_page()
    page_video = ui_page.video

    yield ui_page

    failed = bool(getattr(request.node, "rep_call", None) and request.node.rep_call.failed)
    screenshot_policy = runtime_config.screenshot

    if not ui_page.is_closed():
        if screenshot_policy == "always" or (screenshot_policy == "only-on-failure" and failed):
            screenshot_path = build_artifact_path(
                SCREENSHOTS_DIR,
                request.node.nodeid,
                ".png",
                runtime_config.browser,
            )
            ui_page.screenshot(path=str(screenshot_path), full_page=True)
            if failed:
                allure.attach.file(
                    str(screenshot_path),
                    name="failure-screenshot",
                    attachment_type=allure.attachment_type.PNG,
                )
        ui_page.close()

    if runtime_config.record_video and page_video:
        video_path = page_video.path()
        if failed:
            allure.attach.file(
                video_path,
                name="video",
                attachment_type="video/webm",
            )


@pytest.fixture()
def test_data(request: pytest.FixtureRequest) -> dict:
    return load_case_data(request)


@pytest.fixture()
def logged_in_page(page, runtime_config: RuntimeConfig):
    login_page = LoginPage(page)
    login_page.open_login_page(runtime_config.base_url)
    login_page.login(runtime_config.credentials.username, runtime_config.credentials.password)
    return page
