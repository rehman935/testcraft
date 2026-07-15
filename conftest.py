import os
import allure
import pytest
from dotenv import load_dotenv

from pages.login_page import LoginPage
from utils.api_client import ApiClient
from utils.ai_helper import analyze_failure

# Load variables from a .env file (e.g. BASE_URL) into the environment
load_dotenv()


@pytest.fixture(scope="session")
def base_url():
    """
    The URL our tests point at. Reads from .env so it's never hardcoded
    in test files — switching environments (dev/stage/prod) means
    changing one line in .env, not editing every test.
    """
    return os.getenv("BASE_URL", "https://www.saucedemo.com")


@pytest.fixture(scope="session")
def browser_context_args(browser_context_args):
    """
    This fixture name is special — pytest-playwright looks for it
    automatically and merges whatever we return here into every
    browser context it creates. We're not replacing Playwright's
    setup, we're extending it.
    """
    return {
        **browser_context_args,
        "viewport": {"width": 1440, "height": 900},
        "ignore_https_errors": True,
    }


@pytest.fixture
def login_page(page, base_url):
    """
    Hands the test a ready-to-use LoginPage: browser already open,
    already navigated to the login screen. The test just calls
    login_page.login(...) — no setup boilerplate inside the test itself.

    Notice this fixture takes 'page' and 'base_url' as parameters —
    both are fixtures too ('page' comes free from pytest-playwright).
    Fixtures can depend on other fixtures; pytest resolves the chain
    automatically.
    """
    login = LoginPage(page)
    login.goto(base_url)
    return login


@pytest.fixture(scope="session")
def api_base_url():
    """Separate from base_url — the API and UI live on different domains here."""
    return os.getenv("API_BASE_URL", "https://automationexercise.com/api")


@pytest.fixture
def api_client(api_base_url):
    """Hands tests a ready ApiClient, no browser involved at all."""
    return ApiClient(api_base_url)


@pytest.fixture(autouse=True)
def set_default_timeout(request):
    """
    Sets a consistent default timeout (10s) for every locator action
    and expect() assertion — instead of relying on Playwright's raw
    default, which can behave differently across machines. A slower
    CI runner is a common source of flakiness that has nothing to do
    with your actual test logic; a slightly more generous, EXPLICIT
    timeout accounts for that without masking real bugs.

    Same guard as before: only touches 'page' if the test actually
    uses one, so pure API tests never trigger a browser launch.
    """
    if "page" in request.fixturenames:
        page = request.getfixturevalue("page")
        page.set_default_timeout(10000)


# --- Screenshot-on-failure ---------------------------------------------
#
# We take the screenshot directly inside this hook, not in a separate
# fixture. Why: a fixture's teardown code runs AFTER pytest has already
# started tearing down other fixtures it depends on — including 'page',
# since our fixture never declared 'page' as its own parameter. That
# caused "fixture value not available, already torn down."
#
# item.funcargs holds the actual live fixture values the test used,
# and this hook runs right after the test body finishes ('call' phase),
# before any teardown has started — so 'page' is still open here.

@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    rep = outcome.get_result()
    setattr(item, f"rep_{rep.when}", rep)

    if rep.when == "call" and rep.failed:
        page = item.funcargs.get("page")
        if page:
            allure.attach(
                page.screenshot(),
                name="screenshot-on-failure",
                attachment_type=allure.attachment_type.PNG,
            )

        # AI failure triage — only runs for failures, never for passing
        # tests, since there's nothing to analyze and no reason to spend
        # API calls on it.
        error_message = str(call.excinfo.value) if call.excinfo else "Unknown error"
        ai_summary = analyze_failure(item.name, error_message)
        allure.attach(
            ai_summary,
            name="ai-failure-analysis",
            attachment_type=allure.attachment_type.TEXT,
        )