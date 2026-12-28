import re

import pytest
from playwright.sync_api import Page, expect


@pytest.mark.hybrid
def test_authenticated_user_can_open_account_via_api_token(
    page: Page,
    auth_token: str,
) -> None:
    """TC-HYB-01: Authenticate via API token and open /account without using the login UI."""
    page.add_init_script(f"window.localStorage.setItem('auth-token', '{auth_token}');")
    page.goto("/account")

    expect(page).to_have_url(re.compile(r".*/account$"))
    expect(page.get_by_test_id("page-title")).to_have_text("My account")
    expect(page.get_by_test_id("nav-menu")).to_be_visible()


