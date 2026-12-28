
# Test Plan — Toolshop (Practice Software Testing)

## 1. Objective & Target Application
Validate core e-commerce search, authentication, cart CRUD lifecycle, catalog browsing, form validation, and error resilience across API and UI layers.

- **Web UI:** https://practicesoftwaretesting.com
- **REST API:** https://api.practicesoftwaretesting.com (Swagger: `/docs`)

## 2. Scope
- **In Scope:** Product search & filtering, user authentication (API & hybrid session), cart API CRUD lifecycle, category navigation, price sorting, contact form validation, and cart error resilience via network mocking.
- **Out of Scope:** Third-party payment processing, email delivery, load/performance testing.

## 3. Testing Strategy (API vs. UI)
| Layer | Purpose | Why This Layer |
| :--- | :--- | :--- |
| **API (`APIRequestContext`)** | Search contracts, auth status codes, cart CRUD lifecycle | Fast, stable, no browser overhead |
| **Hybrid (API + UI)** | Authenticate via API, verify authenticated UI flows | Avoids repeating slow UI login in every test |
| **UI (Browser E2E)** | Dropdown navigation, sorting, form validation | Verifies real rendering and user interaction |
| **Network Mocking (`page.route`)** | Backend `404` / `204` failure handling | Reproduces rare server failures deterministically |

## 4. Test Scenarios

### API Layer
| ID | Priority | Scenario | Expected Result |
| :--- | :---: | :--- | :--- |
| `TC-API-01` | P0 | Search existing product (`GET /products/search?q=hammer`) | HTTP `200`; `data` is non-empty and all returned names match `"hammer"` (case-insensitive) |
| `TC-API-02` | P1 | Search non-existent product (`GET /products/search?q=xyznotfound`) | HTTP `200`; `data` is an empty list `[]` |
| `TC-API-03` | P0 | Login with valid credentials (`POST /users/login`) | HTTP `200`; response contains non-empty `access_token` |
| `TC-API-04` | P0 | Login with invalid password / unknown email (`POST /users/login`) | HTTP `401`; response contains `error` message |
| `TC-API-05` | P1 | Cart CRUD lifecycle (`POST /carts` → `GET /carts/{id}` → `DELETE /carts/{id}`) | Cart is created (`201` with `id`), retrieved (`200`), and cleanly deleted (`204`) |

### UI & Hybrid Layer
| ID | Priority | Scenario | Expected Result |
| :--- | :---: | :--- | :--- |
| `TC-UI-01` | P1 | Open **Categories** dropdown and select a category | Dropdown expands with category options; selecting one navigates to the matching category page |
| `TC-UI-02` | P1 | Sort products by price (Low → High and High → Low) | Displayed product prices match ascending / descending numerical order |
| `TC-UI-03` | P2 | Contact form **Message** field validation with 50+ characters | Validation error clears once input meets the 50-character minimum *(tracks exploratory defect below)* |
| `TC-HYB-01` | P0 | Authenticate via API and open authenticated user account page | Session is active without using the UI login form |

### Network Mocking Layer
| ID | Priority | Scenario | Expected Result |
| :--- | :---: | :--- | :--- |
| `TC-MOCK-01` | P2 | Mock Cart API to return `404` or `204` when opening Cart | UI handles empty/missing cart gracefully without crashing or showing stale items |

## 5. Exploratory Findings & Risks
- **Potential Defect (`Contact > Message` validation — `TC-UI-03`):** During manual exploratory testing of the Contact page, the minimum-length validation error remained visible even after entering 50+ characters. Tracked for formal repro and documentation in `docs/bug-reports.md`.
