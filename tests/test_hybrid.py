import pytest
from playwright.sync_api import expect


@pytest.mark.regression
def test_api_product_appears_on_products_page(api_client, page):
    """
    The hybrid pattern: fetch real data from the API first, then use
    that data to drive a UI assertion — instead of hardcoding a product
    name in the test, we ask the backend what actually exists right now.

    Why this matters: if someone renames or removes this product in the
    backend, a hardcoded UI test would just silently test the wrong
    thing. This version stays correct automatically.
    """
    response = api_client.get("/productsList")
    products = response.json()["products"]
    first_product_name = products[0]["name"]

    page.goto("https://automationexercise.com/products")

    # expect() with a Locator built from page text — auto-waits for the
    # products grid to finish rendering before checking, same reasoning
    # as Step 4's expect(page).to_have_url(...)
    expect(page.get_by_text(first_product_name).first).to_be_visible()