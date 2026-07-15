from playwright.sync_api import Page


class BasePage:
    """
    Parent class for all page objects. Holds actions common to every
    page (click, fill, text) so individual page classes don't repeat
    this boilerplate.

    Every page class inherits from this and gets these methods for free.
    """

    def __init__(self, page: Page):
        self.page = page

    def click(self, locator: str):
        self.page.locator(locator).click()

    def fill(self, locator: str, text: str):
        self.page.locator(locator).fill(text)

    def get_text(self, locator: str) -> str:
        return self.page.locator(locator).inner_text()

    def is_visible(self, locator: str) -> bool:
        return self.page.locator(locator).is_visible()

    def goto(self, url: str):
        self.page.goto(url)