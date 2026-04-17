from __future__ import annotations

from pages.base_page import BasePage


class UserDropdownComponent(BasePage):
    USER_DROPDOWN = ".oxd-userdropdown-tab"
    LOGOUT_LINK = "a:has-text('Logout')"

    def open_user_menu(self) -> None:
        self.click(self.USER_DROPDOWN)

    def logout(self) -> None:
        self.open_user_menu()
        self.click(self.LOGOUT_LINK)
