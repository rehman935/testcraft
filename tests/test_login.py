import pytest
from playwright.sync_api import expect
from utils.data_loader import load_json

# Loaded once, at collection time (when pytest first scans this file —
# before any test runs). This is important: parametrize needs the data
# available immediately, so it can't come from a fixture, which only
# runs later, during test execution.
users_data = load_json("users.json")


@pytest.mark.smoke
@pytest.mark.parametrize(
    "user",
    users_data["valid_users"],
    ids=[u["username"] for u in users_data["valid_users"]],
)
def test_valid_login(login_page, page, user):
    """
    Runs once per entry in valid_users. Each run shows up in pytest's
    output individually, e.g.:
        test_valid_login[standard_user]
        test_valid_login[problem_user]
    thanks to the 'ids' argument giving each run a readable name
    instead of an unhelpful "user0", "user1".
    """
    login_page.login(user["username"], user["password"])
    expect(page).to_have_url("https://www.saucedemo.com/inventory.html")
    # temporarily break something, e.g. in test_login.py:
    #expect(page).to_have_url("https://www.saucedemo.com/wrong-url.html")


@pytest.mark.regression
@pytest.mark.parametrize(
    "user",
    users_data["invalid_users"],
    ids=[u["username"] or "empty_credentials" for u in users_data["invalid_users"]],
)
def test_invalid_login_shows_error(login_page, user):
    """Runs once per entry in invalid_users, checking the right error appears."""
    login_page.login(user["username"], user["password"])

    assert login_page.has_error()
    assert user["expected_error"] in login_page.get_error_message().lower()

