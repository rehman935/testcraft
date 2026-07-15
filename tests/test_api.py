import pytest


@pytest.mark.smoke
def test_get_products_list_returns_200(api_client):
    """
    Pure API test — no browser, no page object, runs in milliseconds.
    Confirms the products endpoint is up and returns valid data,
    something a UI test would take several seconds to indirectly check
    by loading a whole page.
    """
    response = api_client.get("/productsList")

    assert response.status_code == 200
    body = response.json()
    assert "products" in body
    assert len(body["products"]) > 0


@pytest.mark.regression
def test_products_have_required_fields(api_client):
    """Schema validation — every product should have id, name, price, category."""
    response = api_client.get("/productsList")
    products = response.json()["products"]

    first_product = products[0]
    for field in ["id", "name", "price", "category"]:
        assert field in first_product, f"Missing field: {field}"