# Toolshop Hybrid API + UI Test Suite (Playwright + Python)

[![Playwright Tests](https://github.com/vyhoang/toolshop-playwright-python/actions/workflows/playwright.yml/badge.svg)](https://github.com/vyhoang/toolshop-playwright-python/actions/workflows/playwright.yml)

End-to-end QA automation project for [Practice Software Testing (Toolshop)](https://practicesoftwaretesting.com/) and its [REST API](https://api.practicesoftwaretesting.com/docs), built with **Python**, **Pytest**, and **Playwright**.

See [docs/test-plan.md](docs/test-plan.md) for the test strategy, risk priorities, and full traceability matrix (`TC-API-*`, `TC-UI-*`, `TC-HYB-*`, `TC-MOCK-*`).

## What's Covered

### REST API (`tests/test_api.py`)
- `TC-API-01` / `TC-API-02`: Product search contract checks (matching results + empty result handling)
- `TC-API-03` / `TC-API-04`: Auth login token validation (`200`) and negative login checks (`401`)
- `TC-API-05`: Stateful Cart CRUD lifecycle (`POST /carts` → `GET` → `DELETE` → verify `404`)

### UI & Boundary Testing (`tests/test_ui.py`)
- `TC-UI-01`: Category dropdown navigation and page title verification
- `TC-UI-02`: Parametrized price sorting (Low → High and High → Low) synchronized with backend API responses
- `TC-UI-03`: Boundary value analysis on Contact form message length (`49` vs `50` characters)

### Hybrid API + UI Auth (`tests/test_hybrid.py`)
- `TC-HYB-01`: Authenticates once via `POST /users/login`, injects the JWT into `localStorage`, and opens `/account` without repeating UI login

### Network Mocking (`tests/test_mock.py`)
- `TC-MOCK-01`: Simulates `404 Not Found` on `GET /carts/*` to verify checkout blocks progression and renders safely
- Simulates empty `/products` API response to verify empty-catalog state

## Real Issues I Debugged Building This
- **HTTP `423 Locked` on shared demo account:** Replaced the shared login account with a session fixture that registers a fresh, isolated user via `POST /users/register` (`uuid4`), making parallel CI runs flake-free.
- **Angular SPA sort race condition & HTTP `QUERY`:** Product sorting uses the HTTP `QUERY` method (sending sort params in the body rather than `?sort=`) and triggers `.avif` image loads under `/assets/img/products/`. Filtered `expect_response` to `api.practicesoftwaretesting.com/products` (`GET`/`QUERY`) and asserted DOM render against the API's first price—zero `time.sleep`.
- **Missing empty-cart UX feedback on `404`:** Mocking a `404` cart response revealed that `/checkout` hides the proceed button safely but displays no empty/expired cart message to the user.
- **Cloudflare anti-bot gating in CI:** GitHub Actions Linux Chromium runners triggered Cloudflare verification on the hosted public demo site, so CI runs `firefox` and `webkit` while `chromium` is verified locally (diagnosed via Playwright's Aria snapshot in CI logs).

## Run Locally
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
playwright install chromium

# Run full suite in parallel with HTML report
pytest -v -n auto --html=reports/report.html --self-contained-html

# Run by layer
pytest -v -m api
pytest -v -m "ui or hybrid or mock"
```