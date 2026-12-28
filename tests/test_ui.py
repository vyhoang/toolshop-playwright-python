import re

import pytest
from playwright.sync_api import expect, Page

from pages.home_page import HomePage


@pytest.mark.ui
def test_categories_dropdown_navigation(home_page: HomePage) -> None:
    """TC-UI-01: Categories dropdown navigates to the selected category page."""
    home_page.load()
    home_page.select_category("Hand Tools")
    expect(home_page.page).to_have_url(re.compile(r".*/category/hand-tools"))
    expect(home_page.page_title).to_contain_text("Hand Tools")


@pytest.mark.ui
@pytest.mark.parametrize(
    ("sort_label", "reverse"),
    [
        ("Price (Low - High)", False),
        ("Price (High - Low)", True),
    ],
)
def test_sort_products_by_price(
    home_page: HomePage,
    sort_label: str,
    reverse: bool,
) -> None:
    """TC-UI-02: Price sorting orders displayed products ascending or descending."""
    home_page.load()
    home_page.sort_by(sort_label)

    prices = home_page.get_prices()
    assert len(prices) > 0
    assert prices == sorted(prices, reverse=reverse)


@pytest.mark.ui
@pytest.mark.parametrize(
    ("char_count", "expect_error"),
    [
        (49, True),   # Just below minimum -> error should appear
        (50, False),  # Exact minimum boundary -> error should clear
    ],
)
def test_contact_message_min_length_boundary(
    page: Page,
    char_count: int,
    expect_error: bool,
) -> None:
    """TC-UI-03: Boundary value check for Contact > Message 50-character minimum."""
    page.goto("/contact")
    page.get_by_test_id("message").fill("a" * char_count)
    page.get_by_test_id("contact-submit").click()

    error_banner = page.get_by_test_id("message-error")
    if expect_error:
        expect(error_banner).to_be_visible()
    else:
        expect(error_banner).not_to_be_visible()