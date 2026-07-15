from pages.base_page import BasePage


class LoginPage(BasePage):
    """
    Page object for the SauceDemo login screen.
    Locators and actions specific to this page live here — nowhere else.
    """

    # Locators — using SauceDemo's test-id attributes, not CSS classes.
    # Test IDs are far less likely to change than styling classes,
    # which makes tests more resilient to frontend redesigns.
    USERNAME_INPUT = "[data-test='username']"
    PASSWORD_INPUT = "[data-test='password']"
    LOGIN_BUTTON = "[data-test='login-button']"
    ERROR_MESSAGE = "[data-test='error']"

    def login(self, username: str, password: str):
        """Fills credentials and submits the login form."""
        self.fill(self.USERNAME_INPUT, username)
        self.fill(self.PASSWORD_INPUT, password)
        self.click(self.LOGIN_BUTTON)

    def get_error_message(self) -> str:
        return self.get_text(self.ERROR_MESSAGE)

    def has_error(self) -> bool:
        return self.is_visible(self.ERROR_MESSAGE)