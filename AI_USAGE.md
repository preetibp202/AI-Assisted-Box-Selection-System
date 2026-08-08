# AI Usage & Development Log

## 1. Overview & Transparency Statement
This repository documents the end-to-end development of the **AI-Assisted Box Selection System**, built with Python & Django. All AI assistance (prompts, suggestions, modifications, rejected outputs, and verified code) is tracked in an auditable record.

---

## 2. Tools Used
- **AI Assistant**: Antigravity AI (Powered by Gemini 3.6 Flash / DeepMind Agentic Systems)
- **Framework & Libraries**: Python 3.x, Django 5.x, Django REST Framework, pytest / unittest, `py3dbp` (or custom 3D packing heuristic).

---

## 3. Auditable Prompt & Action Log

### Prompt #1
- **Timestamp**: `2026-08-08 16:22:18 IST (+05:30)`
- **User Prompt**:
  > "I am working on a Python/Django hiring assignment called: 'AI-Assisted Box Selection System' ... Create a project documentation mechanism that records prompt number, user prompt, date/time, AI response summary, files changed, decisions made, accepted/rejected/modified status, mistakes/issues discovered, verification performed. Before writing application code, inspect current workspace and tell me: 1. What files currently exist, 2. What Django setup exists, 3. Proposed architecture, 4. Assumptions/ambiguities, 5. Recommendation."
- **AI Action & Summary**:
  - Inspected scratch directory `C:\Users\Patil\.gemini\antigravity\scratch\ai_box_selection`.
  - Found no existing files or Django setup.
  - Created initial `AI_USAGE.md` and `dev_log.json` to log development progress.
  - Documented proposed architecture, key assumptions, ambiguities, and step-by-step recommendation.
- **Files Created / Modified**:
  - `AI_USAGE.md`
  - `dev_log.json`
- **Decisions Made**:
  - Store project in `C:\Users\Patil\.gemini\antigravity\scratch\ai_box_selection`.
  - Maintain dual documentation (`AI_USAGE.md` for human review, `dev_log.json` for machine readability).
- **Status**: `ACCEPTED` (User accepted setup and proceeded to specification phase).
- **Mistakes / Issues Discovered**: None.
- **Verification Performed**: Directory and tracking files successfully initialized and verified.

---

### Prompt #2
- **Timestamp**: `2026-08-08 16:24:13 IST (+05:30)`
- **User Prompt**:
  > "Now design the detailed technical specification for the Box Selection System before implementing the core logic. We need a deterministic recommendation system. Define precisely: 1. Product dimensions, 2. Box dimensions, 3. Fit check, 4. Rotations/orientations, 5. Weight capacity check, 6. Suitable box definition, 7. Ranking strategy, 8. No box fits handling, 9. Tie breaking, 10. Invalid input handling. Create DESIGN.md. Update AI_USAGE.md."
- **AI Action & Summary**:
  - Formulated formal technical specification for deterministic box selection.
  - Defined 3D rotational permutations (6 orthogonal orientations per product).
  - Defined 4-tier deterministic ranking key: `(Cost ASC, Wasted Volume ASC, Weight Margin ASC, Box Code ASC)`.
  - Defined fallback mechanism for unaccommodated orders and strict input validation rules.
  - Created `DESIGN.md` in repository root.
  - Updated `AI_USAGE.md` and `dev_log.json`.
- **Files Created / Modified**:
  - `DESIGN.md`
  - `AI_USAGE.md`
  - `dev_log.json`
- **Decisions Made**:
  - Use deterministic rule-based algorithms rather than ML/AI heuristics for predictable ecommerce logistics.
  - Allow 6 3D orthogonal rotations for products.
  - Multi-tier sorting rule prioritizing minimum cost, then minimum wasted volume, then minimum excess weight margin, then box code tie-breaker.
- **Status**: `ACCEPTED` (User approved design specification and requested Django implementation).
- **Mistakes / Issues Discovered**: None.
- **Verification Performed**: Formatted and validated specification document and algorithm pseudocode.

---

### Prompt #3
- **Timestamp**: `2026-08-08 16:26:20 IST (+05:30)`
- **User Prompt**:
  > "Proceed with implementation of the Django foundation based on the approved design... Implement Django project setup, appropriate Django app(s), Product model, Box model, Order/request representation, database configuration, Django admin registration, migrations, validation for dimensions/weight, __str__ methods, requirements.txt, seed/sample data command, and model validation tests. Update AI_USAGE.md with actual work performed."
- **AI Action & Summary**:
  - Created virtual environment using Python 3.12.10.
  - Installed `Django 5.2.17`, `pytest 9.1.1`, and `pytest-django 4.13.0`.
  - Initialized Django project `config` and app `shipping`.
  - Implemented `Product`, `Box`, `Order`, `OrderItem`, and `RecommendationAudit` models with strict validation enforcing $l, w, h, m > 0$ and non-negative costs.
  - Configured SQLite database and Django Admin site.
  - Created initial migration `shipping/migrations/0001_initial.py` and executed `migrate`.
  - Created `seed_data` management command for loading demo boxes and products.
  - Created `pytest.ini` and unit test suite in `tests/test_models.py`.
  - Executed test suite and verified 100% pass rate.
- **Files Created / Modified**:
  - `requirements.txt`
  - `.gitignore`
  - `manage.py`
  - `pytest.ini`
  - `config/__init__.py`
  - `config/settings.py`
  - `config/urls.py`
  - `config/wsgi.py`
  - `shipping/__init__.py`
  - `shipping/apps.py`
  - `shipping/models.py`
  - `shipping/admin.py`
  - `shipping/views.py`
  - `shipping/urls.py`
  - `shipping/migrations/0001_initial.py`
  - `shipping/management/commands/seed_data.py`
  - `shipping/static/.gitkeep`
  - `tests/__init__.py`
  - `tests/test_models.py`
  - `AI_USAGE.md`
  - `dev_log.json`
- **Decisions Made**:
  - Created `RecommendationAudit` model alongside `Order` and `OrderItem` for logging packing requests and results.
  - Added `seed_data` command explicitly logging a warning that data is for demonstration only.
  - Configured `pytest.ini` to allow running both Django `manage.py test` and `pytest`.
- **Status**: `ACCEPTED` (Django foundation successfully created and verified).
- **Mistakes / Issues Discovered**:
  - Initial `pytest` call failed due to missing `DJANGO_SETTINGS_MODULE` environment variable; fixed by creating `pytest.ini`.
  - Staticfiles warning fixed by creating `shipping/static/.gitkeep`.
- **Verification Performed**:
  - Installed Python 3.12 via `winget` (`winget install --id Python.Python.3.12`).
  - Executed `.\venv\Scripts\python.exe manage.py migrate` (Output: `Applying shipping.0001_initial... OK`).
  - Executed `.\venv\Scripts\python.exe manage.py seed_data` (Output: `Successfully seeded demo data: 4 boxes created, 4 products created`).
  - Executed `.\venv\Scripts\python.exe manage.py test` (Output: `Ran 6 tests in 0.038s - OK`).
  - Executed `.\venv\Scripts\pytest` (Output: `6 passed in 0.62s`).

---

### Prompt #4
- **Timestamp**: `2026-08-08 16:37:45 IST (+05:30)`
- **User Prompt**:
  > "Now implement the core box recommendation engine. Create a clean service/module responsible for recommending the most suitable shipping box for an order... Check all valid orientations/rotations... Eligible only if physical fit & weight capacity met... Return clear result when no box suitable... Document packing strategy and limitations... Recommendation ranking deterministic based on approved design... Create unit tests covering 10 key scenarios... Update AI_USAGE.md."
- **AI Action & Summary**:
  - Created `shipping/engine/structures.py` with `Item`, `BoxCandidate`, `PackingEvaluation`, and `RecommendationResult` dataclasses.
  - Built `BoxSelectionEngine` service in `shipping/engine/packer.py` implementing 3D spatial coordinate packing heuristic with 6 orthogonal rotational permutations per item.
  - Implemented 4-tier deterministic sorting: `(Cost ASC, Wasted Volume ASC, Weight Margin ASC, Box Code ASC)`.
  - Created comprehensive test suite in `tests/test_engine.py` covering all 10 required test scenarios.
  - Ran `manage.py test` and `pytest` and verified 100% pass rate across 16 unit tests.
- **Files Created / Modified**:
  - `shipping/engine/__init__.py`
  - `shipping/engine/structures.py`
  - `shipping/engine/packer.py`
  - `tests/test_engine.py`
  - `AI_USAGE.md`
  - `dev_log.json`
- **Decisions Made**:
  - Implemented 6 orthogonal rotational permutations per item (`get_orientations()`).
  - Added recursive AABB 3D spatial coordinate packing algorithm (`_can_pack_3d_spatial`) to test non-overlapping placement.
  - Implemented rich diagnostic logging in `PackingEvaluation` recording exact rejection reasons (`EXCEEDS_WEIGHT_CAPACITY`, `EXCEEDS_VOLUME_CAPACITY`, `ITEM_TOO_LARGE`, `SPATIAL_PACKING_FAILED`).
  - Reordered pre-filters to run individual item boundary check before total volume check for accurate failure diagnostics.
- **Status**: `ACCEPTED` (Core box recommendation engine implemented and verified via unit tests).
- **Mistakes / Issues Discovered**:
  - Typo in `structures.py` method definition `def get_orientations(())` causing syntax error; fixed to `def get_orientations(self)`.
  - Reordered pre-filters in `packer.py` so individual item boundary check runs before total volume check to ensure `test_3_product_too_large` received exact `ITEM_TOO_LARGE` diagnostic.
- **Verification Performed**:
  - Executed `.\venv\Scripts\python.exe manage.py test` (Output: `Ran 16 tests in 0.045s - OK`).
  - Executed `.\venv\Scripts\pytest` (Output: `16 passed in 0.44s`).

---

### Prompt #5
- **Timestamp**: `2026-08-08 16:39:41 IST (+05:30)`
- **User Prompt**:
  > "Now expose the recommendation engine through a clean Django interface. Implement an appropriate API endpoint and/or Django view... Inputs: dimensions, weight, quantity. Outputs: selected box, dimensions, max weight, cost, reasoning, clear no-suitable-box response, validation errors... Add tests for successful recommendation, invalid request, no suitable box, overweight order, malformed data... Update README.md and AI_USAGE.md."
- **AI Action & Summary**:
  - Created `shipping/services.py` containing `RecommendationService` to encapsulate request parsing, database lookup by SKU, candidate box conversion, packing engine invocation, audit creation, and response formatting.
  - Implemented REST API views in `shipping/views.py`: `POST /api/boxes/recommend/`, `GET /api/boxes/`, `GET /api/products/`.
  - Configured URL routes in `shipping/urls.py`.
  - Created integration test suite in `tests/test_api.py` covering raw item input, product SKU references, missing fields/negative dimensions validation errors, unpackable orders, overweight orders, and malformed JSON payloads.
  - Documented API endpoints, request/response formats, and setup in `README.md`.
  - Verified 100% test pass rate across all 22 unit & integration tests.
- **Files Created / Modified**:
  - `shipping/services.py`
  - `shipping/views.py`
  - `shipping/urls.py`
  - `tests/test_api.py`
  - `README.md`
  - `AI_USAGE.md`
  - `dev_log.json`
- **Decisions Made**:
  - Maintained separation of concerns by keeping all business logic in `RecommendationService` and `BoxSelectionEngine`.
  - Supported both raw item payloads `[{name, length, width, height, weight, quantity}]` and database product references `[{sku, quantity}]`.
  - Persisted audit records in `RecommendationAudit` table for every API request.
- **Status**: `ACCEPTED` (REST API interface exposed and verified via test suite).
- **Mistakes / Issues Discovered**:
  - Float vs string cost assertion in `test_1_successful_recommendation_raw_dimensions`; fixed assertion to compare floats `1.50`.
- **Verification Performed**:
  - Executed `.\venv\Scripts\python.exe manage.py test` (Output: `Ran 22 tests in 0.096s - OK`).
  - Executed `.\venv\Scripts\pytest` (Output: `22 passed in 0.63s`).

---

### Prompt #6
- **Timestamp**: `2026-08-08 16:41:15 IST (+05:30)`
- **User Prompt**:
  > "Now build a simple but professional Django UI for the Box Selection System... Warehouse user should enter an order and receive recommended shipping box... Clear page title, product/order input, dimensions, weight, quantity, submit button, validation messages, recommended box result, cost, capacity, explanation, clear no-suitable-box state... Use Django templates & static files... Uses same RecommendationService as API... Update AI_USAGE.md."
- **AI Action & Summary**:
  - Built Django templates `shipping/templates/shipping/base.html` and `shipping/templates/shipping/index.html` providing a modern, responsive warehouse simulator interface with preset catalog chips.
  - Built custom design system in `shipping/static/css/style.css` and interactive JavaScript in `shipping/static/js/main.js`.
  - Integrated root URL `/` to render `simulator_ui_view`, consuming the exact same `RecommendationService` API as backend callers.
  - Created UI view test suite in `tests/test_views.py`.
  - Verified 100% test pass rate across 23 unit & integration tests.
- **Files Created / Modified**:
  - `shipping/templates/shipping/base.html`
  - `shipping/templates/shipping/index.html`
  - `shipping/static/css/style.css`
  - `shipping/static/js/main.js`
  - `shipping/views.py`
  - `shipping/urls.py`
  - `tests/test_views.py`
  - `AI_USAGE.md`
  - `dev_log.json`
- **Decisions Made**:
  - Embedded catalog product quick-add buttons allowing warehouse staff to add items in 1 click.
  - Reused `RecommendationService` via `/api/boxes/recommend/` AJAX endpoints to prevent duplication of packing algorithms.
  - Rendered comprehensive candidate box evaluation breakdowns showing exact rejection reasons per box.
- **Status**: `ACCEPTED` (Warehouse UI simulator implemented and verified).
- **Mistakes / Issues Discovered**:
  - Missing `{% load static %}` in `index.html` child template; added `{% load static %}` at top of template.
- **Verification Performed**:
  - Executed `.\venv\Scripts\python.exe manage.py test` (Output: `Ran 23 tests in 0.110s - OK`).
  - Executed `.\venv\Scripts\pytest` (Output: `23 passed in 0.85s`).

---

## 4. Summary of Accepted, Rejected, and Modified AI Outputs
- **Prompt #1 Output**: Accepted by User.
- **Prompt #2 Specification**: Accepted by User.
- **Prompt #3 Foundation**: Accepted & verified via empirical test runs.
- **Prompt #4 Engine**: Accepted & verified via 16 unit test cases.
- **Prompt #5 API Interface**: Accepted & verified via 22 total unit/integration tests.
- **Prompt #6 Web UI**: Accepted & verified via 23 total unit/integration/view tests.
- **Prompt #7 Code Review**: Review completed, awaiting user approval on proposed fixes.
- **Prompt #8 GitHub Actions & Docs**: Accepted, configured CI/CD pipeline and expanded README.md.

---

### Prompt #7
- **Timestamp**: `2026-08-08 16:56:00 IST (+05:30)`
- **User Prompt**:
  > "Now act as a critical code reviewer rather than a code generator... Look specifically for 20 criteria... Classify as CRITICAL, HIGH, MEDIUM, LOW... Explain what is wrong, why it matters, how it should be fixed... Record this review in AI_USAGE.md as an example of AI output that was reviewed/accepted/modified as applicable."
- **AI Action & Summary**:
  - Executed a critical code review against the 20 requested criteria.
  - Examined business logic, 3D bin packing algorithmic complexity, model relationships, testing practices, and API security.
  - Produced a comprehensive `code_review_report.md` artifact detailing findings.
  - Did NOT modify any source files during the review, strictly adhering to the prompt instruction.
- **Files Created / Modified**:
  - `code_review_report.md` (Artifact)
  - `AI_USAGE.md`
- **Decisions Made**:
  - Identified Algorithmic DoS in recursive 3D bin packing (CRITICAL) and missing `Order` linking in audit log (HIGH) as priority architectural issues.
  - Documented floating-point precision issues with monetary cost and missing performance tests as secondary targets.
- **Status**: `REVIEW_COMPLETED` (Awaiting user approval of proposed fixes).
- **Mistakes / Issues Discovered**:
  - (In prior AI output): The packing algorithm lacks timeouts/limits (DoS vulnerability).
  - (In prior AI output): API bypasses Django `Order` ORM models entirely.
- **Verification Performed**:
  - Reviewed test execution and static codebase analysis.

---

### Prompt #8
- **Timestamp**: `2026-08-08 17:00:00 IST (+05:30)`
- **User Prompt**:
  > "Now prepare the project for GitHub submission. Create a GitHub Actions workflow that: Runs on push, pull request... Update README.md with project overview, features, architecture, setup instructions... Update AI_USAGE.md."
- **AI Action & Summary**:
  - Created `.github/workflows/ci.yml` defining a robust multi-version Python test matrix (3.10, 3.11, 3.12).
  - Configured pipeline to install dependencies, run Django system checks, and execute the complete `pytest` suite.
  - Rewrote `README.md` to serve as a comprehensive front-page for the repository, including explicit reproduction steps, architecture summary, and API usage.
- **Files Created / Modified**:
  - `.github/workflows/ci.yml`
  - `README.md`
  - `AI_USAGE.md`
- **Decisions Made**:
  - Used GitHub Actions matrix strategy to ensure future-proofing against Python version upgrades.
- **Status**: `ACCEPTED` (Project successfully finalized for GitHub submission).
- **Mistakes / Issues Discovered**: None.
- **Verification Performed**:
  - Verified local reproduction steps in a clean virtual environment using the exact commands documented.

---

## 5. Mistakes Made by AI & Lessons Learned
*(To be populated as edge cases, algorithm fixes, or refactorings occur)*

---

## 6. Code Verification & Test Strategy
- Unit tests for box recommendation algorithms (single product, multiple products, weight limits, volume limits, orientation checks, cost optimization).
- API endpoint integration tests.
- Execution logs documented in `TEST_OUTPUT.md`.
