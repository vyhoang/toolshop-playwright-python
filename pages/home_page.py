from playwright.sync_api import Locator, Page, expect


"""Page object for the Toolshop home and catalog screens."""
class HomePage: 
    def __init__(self, page: Page) -> None:
        self.page = page
        self.categories_menu: Locator = page.get_by_test_id("nav-categories")
        self.sort_dropdown: Locator = page.get_by_test_id("sort")
        self.product_prices: Locator = page.get_by_test_id("product-price")
        self.page_title: Locator = page.get_by_test_id("page-title")

    def load(self) -> "HomePage":
        self.page.goto("/")
        self.product_prices.first.wait_for()
        return self

    def open_categories_menu(self) -> None:
        self.categories_menu.click()

    def select_category(self, category_name: str) -> None:
        self.open_categories_menu()
        self.page.get_by_role("link", name=category_name).click()

    def sort_by(self, sort_label: str) -> None:
        with self.page.expect_response(
            lambda r: r.url.startswith("https://api.practicesoftwaretesting.com/products")
            and r.request.method in ("GET", "QUERY")
            and r.status == 200
        ) as resp_info:
            self.sort_dropdown.select_option(label=sort_label)

        first_api_price = resp_info.value.json()["data"][0]["price"]
        expect(self.product_prices.first).to_have_text(f"${first_api_price:.2f}")

    def get_prices(self) -> list[float]:
        return [
            float(price.replace("$", "").strip())
            for price in self.product_prices.all_inner_texts()
        ]

