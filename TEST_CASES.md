# Test Cases & Verification Matrix

The Box Selection System test suite comprises **31 comprehensive automated test cases** covering model validations, 3D rotational bin packing heuristics, 4-tier deterministic ranking rules, REST API endpoints, edge cases, and UI template views.

---

| Test ID | Test Category | Scenario Description | Input Payload / Parameters | Expected Result | Actual Result | Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `TC-MOD-01` | Model | Valid Product & Volume Calculation | `Product(length=10, width=5, height=4, weight=0.5)` | Volume = $200.0\text{ cm}^3$, `__str__` formatted | Volume = $200.0\text{ cm}^3$, `__str__` matches | **PASSED** |
| `TC-MOD-02` | Model | Negative Product Dimensions | `Product(length=-10, width=0, height=4, weight=-0.5)` | `ValidationError` raised on `full_clean()` | `ValidationError` raised | **PASSED** |
| `TC-MOD-03` | Model | Valid Box & Volume Calculation | `Box(internal_length=30, width=20, height=15, max_weight=10)` | Usable Volume = $9000.0\text{ cm}^3$ | Usable Volume = $9000.0\text{ cm}^3$ | **PASSED** |
| `TC-MOD-04` | Model | Negative Box Capacity & Cost | `Box(max_weight_capacity=-5.0, cost=-1.0)` | `ValidationError` raised on `full_clean()` | `ValidationError` raised | **PASSED** |
| `TC-MOD-05` | Model | Order Aggregations | Order with 2x Product A ($1\text{kg}, 1000\text{cm}^3$) + 1x Product B ($2\text{kg}, 1000\text{cm}^3$) | Total Weight = $4.0\text{kg}$, Total Volume = $3000.0\text{cm}^3$ | Weight = $4.0\text{kg}$, Volume = $3000.0\text{cm}^3$ | **PASSED** |
| `TC-MOD-06` | Model | Invalid Order Item Quantity | `OrderItem(quantity=0)` | `ValidationError` raised on `full_clean()` | `ValidationError` raised | **PASSED** |
| `TC-ENG-01` | Engine | Exact Dimension Fit | Item ($20 \times 15 \times 10\text{ cm}$), Box ($20 \times 15 \times 10\text{ cm}$) | Fits with $100\%$ space efficiency, $0\text{ cm}^3$ wasted volume | Recommended `BOX-SMALL`, $100\%$ efficiency | **PASSED** |
| `TC-ENG-02` | Engine | Fit with 3D Rotation | Item ($10 \times 20 \times 15\text{ cm}$), Box ($20 \times 15 \times 10\text{ cm}$) | Fits after $90^\circ$ spatial rotation | Recommended `BOX-SMALL` | **PASSED** |
| `TC-ENG-03` | Engine | Product Too Large | Item ($25 \times 16 \times 12\text{ cm}$), Box ($20 \times 15 \times 10\text{ cm}$) | Rejects box with `ITEM_TOO_LARGE` reason | `ITEM_TOO_LARGE` reason logged | **PASSED** |
| `TC-ENG-04` | Engine | Overweight Order | Item ($8\text{ kg}$), Box Max Capacity ($5\text{ kg}$) | Rejects box with `EXCEEDS_WEIGHT_CAPACITY` reason | `EXCEEDS_WEIGHT_CAPACITY` reason logged | **PASSED** |
| `TC-ENG-05` | Engine | Multiple Eligible Boxes | Small Item ($10 \times 10 \times 5\text{ cm}$), 4 Catalog Boxes | All 4 boxes marked eligible | 4 eligible evaluations logged | **PASSED** |
| `TC-ENG-06` | Engine | Cheapest Suitable Box | Item fits Small ($\$1.50$), Medium ($\$3.00$), Large ($\$5.50$) | Selects Small Mailer Box ($\$1.50$) | Recommended `BOX-SMALL` ($\$1.50$) | **PASSED** |
| `TC-ENG-07` | Engine | Cost Tie-Breaker by Wasted Volume | Box A (Vol $17500$, Cost $\$3$), Box B (Vol $24000$, Cost $\$3$) | Selects Box A (less wasted volume) | Recommended `BOX-MEDIUM` | **PASSED** |
| `TC-ENG-08` | Engine | No Suitable Box | Item ($200 \times 100 \times 100\text{ cm}, 50\text{ kg}$) | Returns `is_success=False` with diagnostic breakdown | `is_success=False` returned | **PASSED** |
| `TC-ENG-09` | Engine | Invalid Item Dimensions | `Item(length=-5.0)` | `ValueError` raised | `ValueError` raised | **PASSED** |
| `TC-ENG-10` | Engine | Invalid Item Weight | `Item(weight=-1.0)` | `ValueError` raised | `ValueError` raised | **PASSED** |
| `TC-API-01` | API | Successful Raw Dimensions | `POST /api/boxes/recommend/` with raw item dimensions | Status `SUCCESS`, HTTP 200, returns recommended box | Status `SUCCESS`, HTTP 200, `BOX-SML` | **PASSED** |
| `TC-API-02` | API | Successful Product SKU | `POST /api/boxes/recommend/` with `{"sku": "SKU-BOOK-01"}` | Resolves product SKU from DB, returns recommended box | Status `SUCCESS`, HTTP 200, `BOX-SML` | **PASSED** |
| `TC-API-03` | API | Invalid Request Fields | Missing `weight` or negative `length` in payload | HTTP 400 Bad Request with field error description | HTTP 400 Bad Request returned | **PASSED** |
| `TC-API-04` | API | Unpackable Order | Huge item exceeding all catalog boxes | Status `UNPACKABLE`, HTTP 200, `recommended_box: null` | Status `UNPACKABLE`, HTTP 200 | **PASSED** |
| `TC-API-05` | API | Overweight Item API | Item weight ($10\text{ kg}$) > Small Box capacity ($5\text{ kg}$) | Selects Large Box ($25\text{ kg}$ capacity) | Recommended `BOX-LRG` | **PASSED** |
| `TC-API-06` | API | Malformed JSON Payload | Send string `"NOT_JSON"` to API endpoint | HTTP 400 Bad Request `"Malformed JSON payload"` | HTTP 400 Bad Request returned | **PASSED** |
| `TC-EDG-01` | Edge | Zero Quantity | Item with `quantity: 0` | HTTP 400 Bad Request | HTTP 400 Bad Request returned | **PASSED** |
| `TC-EDG-02` | Edge | Negative Quantity | Item with `quantity: -2` | HTTP 400 Bad Request | HTTP 400 Bad Request returned | **PASSED** |
| `TC-EDG-03` | Edge | Extreme Large Dimensions | Item length = $1,000,000\text{ cm}$ | Status `UNPACKABLE`, HTTP 200 | Status `UNPACKABLE`, HTTP 200 | **PASSED** |
| `TC-EDG-04` | Edge | Extreme Large Weight | Item weight = $1,000,000\text{ kg}$ | Status `UNPACKABLE`, HTTP 200 | Status `UNPACKABLE`, HTTP 200 | **PASSED** |
| `TC-EDG-05` | Edge | Equal Cost Wasted Volume Tie | Two $\$3.00$ boxes, Box A ($9000\text{cm}^3$), Box B ($24000\text{cm}^3$) | Selects Box A (minimum wasted space) | Recommended `BOX-ALPHA` | **PASSED** |
| `TC-EDG-06` | Edge | Equal Fit Box Code Tie-Breaker | Box Alpha & Box Beta identical cost, vol, capacity | Selects Box Alpha (`BOX-ALPHA` < `BOX-BETA`) | Recommended `BOX-ALPHA` | **PASSED** |
| `TC-EDG-07` | Edge | Empty Items Order | Payload `{"items": []}` | HTTP 400 Bad Request `"Items list cannot be empty"` | HTTP 400 Bad Request returned | **PASSED** |
| `TC-EDG-08` | Edge | Algorithm Determinism | Run box recommendation 100 consecutive times | 100% identical recommended box output | 100% identical outputs | **PASSED** |
| `TC-VIEW-01`| View | Simulator UI Rendering | `GET /` | HTTP 200 OK, renders `index.html` template with products | HTTP 200 OK, template rendered | **PASSED** |
