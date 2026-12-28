import pytest
from playwright.sync_api import Page, expect

@pytest.mark.mock
def test_missing_cart_404_shows_empty_state(page: Page) -> None:
    """TC-MOCK-01: When the Cart API returns 404, checkout handles it gracefully."""

    page.add_init_script("window.sessionStorage.setItem('cart_id', 'expired-cart-123');")
    page.route(
        "**/carts/*",
        lambda route: route.fulfill(status=404, json={"message": "Cart not found"}),
    
    )
    page.goto("/checkout")

    expect(page.get_by_role("listitem").filter(has_text="Cart")).to_be_visible()
    expect(page.get_by_test_id("product-title")).to_have_count(0)
    expect(page.get_by_test_id("proceed-1")).not_to_be_visible()


@pytest.mark.mock
def test_empty_product_catalog_api_response(page: Page) -> None:
    """When GET /products returns an empty list, no product cards are rendered."""
    page.route(
        "https://api.practicesoftwaretesting.com/products*",
        lambda route: route.fulfill(
            status=200,
            json={
                "current_page": 1,
                "data": [],
                "from": 0,
                "last_page": 9,
                "to": 0,
                "total": 0,
            
            },
        ),
    )

    page.goto("/")

    expect(page.get_by_test_id("product-price")).to_have_count(0)
    expect(page.get_by_test_id("no-results")).to_be_visible()
