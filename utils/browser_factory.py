from __future__ import annotations

from typing import Any

from playwright.sync_api import Browser, BrowserContext, Playwright

from config.settings import RuntimeConfig


def launch_browser(playwright: Playwright, runtime_config: RuntimeConfig) -> Browser:
    browser_map = {
        "chromium": playwright.chromium,
        "firefox": playwright.firefox,
        "webkit": playwright.webkit,
    }
    if runtime_config.browser not in browser_map:
        raise ValueError(f"Unsupported browser: {runtime_config.browser}")

    return browser_map[runtime_config.browser].launch(
        headless=runtime_config.headless,
        slow_mo=runtime_config.slow_mo,
    )


def create_browser_context(
    browser: Browser,
    runtime_config: RuntimeConfig,
    video_dir: str | None = None,
) -> BrowserContext:
    context_options: dict[str, Any] = {
        "ignore_https_errors": True,
        "accept_downloads": True,
        "viewport": {"width": 1440, "height": 900},
    }
    if video_dir:
        context_options["record_video_dir"] = video_dir

    context = browser.new_context(**context_options)
    context.set_default_timeout(runtime_config.timeout)
    context.set_default_navigation_timeout(runtime_config.navigation_timeout)
    return context
