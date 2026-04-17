from __future__ import annotations

from typing import Union

from playwright.sync_api import Locator, Page, expect


Selector = Union[str, Locator]


class BasePage:
    def __init__(self, page: Page):
        self.page = page

    def _locator(self, selector: Selector) -> Locator:
        return selector if isinstance(selector, Locator) else self.page.locator(selector)

    def open(self, url: str) -> None:
        self.page.goto(url, wait_until="domcontentloaded")

    def click(self, selector: Selector) -> None:
        self._locator(selector).click()

    def fill(self, selector: Selector, value: str) -> None:
        self._locator(selector).fill(value)

    def type(self, selector: Selector, value: str) -> None:
        self._locator(selector).press_sequentially(value)

    def wait_for_visible(self, selector: Selector) -> Locator:
        locator = self._locator(selector)
        expect(locator).to_be_visible()
        return locator

    def get_text(self, selector: Selector) -> str:
        return self._locator(selector).inner_text().strip()

    def is_visible(self, selector: Selector) -> bool:
        return self._locator(selector).is_visible()

    def screenshot(self, path: str) -> None:
        self.page.screenshot(path=path, full_page=True)
