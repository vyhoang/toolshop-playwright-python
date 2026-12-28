import os
import uuid
from collections.abc import Generator

import pytest
from dotenv import load_dotenv
from playwright.sync_api import APIRequestContext, Playwright, Page
from pages.home_page import HomePage

load_dotenv()


@pytest.fixture(scope="session")
def api_context(playwright: Playwright) -> Generator[APIRequestContext, None, None]:
    """Shared Playwright APIRequestContext for Toolshop REST API tests."""
    context = playwright.request.new_context(
        base_url="https://api.practicesoftwaretesting.com",
        extra_http_headers={"Accept": "application/json"},
    )
    yield context
    context.dispose()


@pytest.fixture(scope="session")
def user_credentials(api_context: APIRequestContext) -> dict[str, str]:
    """Use env credentials if provided; otherwise register an isolated demo user via API."""
    env_email = os.getenv("TOOLSHOP_EMAIL")
    env_password = os.getenv("TOOLSHOP_PASSWORD")
    if env_email and env_password:
        return {"email": env_email, "password": env_password}

    email = f"qa_{uuid.uuid4().hex[:8]}@example.com"
    password = "Pass$w0rd1!"
    resp = api_context.post(
        "/users/register",
        data={
            "first_name": "Vy",
            "last_name": "Tester",
            "dob": "1995-05-15",
            "phone": "5551234567",
            "email": email,
            "password": password,
            "address": {
                "street": "101 Testing Dr",
                "city": "Dallas",
                "state": "TX",
                "country": "US",
                "postal_code": "75001",
            },
        },
    )
    assert resp.status == 201, f"Failed to register test user: {resp.status} {resp.text()}"
    return {"email": email, "password": password}


@pytest.fixture(scope="session", autouse=True)
def configure_test_id(playwright: Playwright) -> None:
    """Toolshop uses data-test attributes instead of data-testid."""
    playwright.selectors.set_test_id_attribute("data-test")


@pytest.fixture(scope="session")
def auth_token(
    api_context: APIRequestContext,
    user_credentials: dict[str, str],
) -> str:
    """Authenticate once via REST API and return the JWT access_token."""
    resp = api_context.post("/users/login", data=user_credentials)
    assert resp.status == 200
    return resp.json()["access_token"]

@pytest.fixture
def home_page(page: Page) -> HomePage:
    return HomePage(page)
