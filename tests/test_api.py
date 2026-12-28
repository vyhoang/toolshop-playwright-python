import pytest
from playwright.sync_api import APIRequestContext


@pytest.mark.api
def test_search_existing_product(api_context: APIRequestContext) -> None:
    """TC-API-01: Test searching for an existing product."""
    resp = api_context.get("/products/search", params={"q": "hammer"})
    assert resp.status == 200
    body = resp.json()
    assert "data" in body
    assert len(body["data"]) > 0
    assert all("hammer" in product["name"].lower() for product in body["data"])


@pytest.mark.api
def test_search_non_existing_product(api_context: APIRequestContext) -> None:
    """TC-API-02: Test searching for a non-existing product."""
    resp = api_context.get("/products/search", params={"q": "abcnotfound123"})
    assert resp.status == 200
    body = resp.json()
    assert "data" in body
    assert len(body["data"]) == 0
    

@pytest.mark.api
def test_valid_user_login(api_context: APIRequestContext, user_credentials: dict[str, str]) -> None:
    """TC-API-03: Test logging in with valid user credentials."""
    resp = api_context.post("/users/login", data=user_credentials)
    assert resp.status == 200
    body = resp.json()
    assert "access_token" in body
    assert isinstance(body["access_token"], str)
    assert len(body["access_token"]) > 0


@pytest.mark.api
@pytest.mark.parametrize("email,password", [
    ("invalid-email-format", "wrongpassword"),
    ("nonexistent@example.com", "welcome01"),
])
def test_invalid_user_login(api_context: APIRequestContext, email: str, password: str) -> None:
    """TC-API-04: Test logging in with invalid user credentials."""
    resp = api_context.post("/users/login", data={"email": email, "password": password})
    assert resp.status == 401
    body = resp.json()
    assert "error" in body
    assert body["error"] == "Unauthorized"


@pytest.mark.api
def test_cart_crud_lifecycle(api_context: APIRequestContext) -> None:
    """TC-API-05: Test creating, reading, and deleting a cart via REST API."""
    # Create
    create_resp = api_context.post("/carts")
    assert create_resp.status == 201
    cart_id = create_resp.json()["id"]

    # Read
    get_resp = api_context.get(f"/carts/{cart_id}")
    assert get_resp.status == 200
    assert get_resp.json()["id"] == cart_id

    # Delete
    delete_resp = api_context.delete(f"/carts/{cart_id}")
    assert delete_resp.status == 204

    # Verify deleted
    verify_resp = api_context.get(f"/carts/{cart_id}")
    assert verify_resp.status == 404