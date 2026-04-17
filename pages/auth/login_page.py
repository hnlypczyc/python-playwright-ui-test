from __future__ import annotations

from playwright.sync_api import expect

from pages.base_page import BasePage


class LoginPage(BasePage):
    USERNAME_INPUT = "input[name='username']"
    PASSWORD_INPUT = "input[name='password']"
    LOGIN_BUTTON = "button[type='submit']"
    LOGIN_TITLE = "h5:has-text('Login')"
    ERROR_MESSAGE = ".oxd-alert-content-text"

    def open_login_page(self, base_url: str) -> None:
        self.open(base_url)
        self.assert_loaded()

    def assert_loaded(self) -> None:
        expect(self.page.locator(self.LOGIN_TITLE)).to_be_visible()
        expect(self.page.locator(self.USERNAME_INPUT)).to_be_visible()
        expect(self.page.locator(self.PASSWORD_INPUT)).to_be_visible()

    def fill_username(self, username: str) -> None:
        self.fill(self.USERNAME_INPUT, username)

    def fill_password(self, password: str) -> None:
        self.fill(self.PASSWORD_INPUT, password)

    def submit(self) -> None:
        self.page.locator(self.LOGIN_BUTTON).click(no_wait_after=True)

    def login(self, username: str, password: str) -> None:
        self.fill_username(username)
        self.fill_password(password)
        self.submit()

    def get_error_message(self) -> str:
        expect(self.page.locator(self.ERROR_MESSAGE)).to_be_visible(timeout=15000)
        return self.get_text(self.ERROR_MESSAGE)
