# AI-Assisted Box Selection System

## Project Overview
A deterministic, rule-based Django application designed to recommend the most cost-effective and dimensionally suitable shipping box for ecommerce orders. Built with Python 3.12, Django 5.x, and Django REST API views.

## Features
- **Deterministic 3D Box Packing Engine**: Evaluates item fit using 6 orthogonal 3D spatial rotations per product.
- **4-Tier Cost Optimization**: Ranks suitable boxes deterministically by **Cost $\rightarrow$ Wasted Volume $\rightarrow$ Weight Margin $\rightarrow$ Box Code**.
- **Transparent Diagnostics**: Provides clear explanations for selected boxes and failure rationale for rejected boxes (`EXCEEDS_WEIGHT_CAPACITY`, `EXCEEDS_VOLUME_CAPACITY`, `ITEM_TOO_LARGE`, `SPATIAL_PACKING_FAILED`).
- **Flexible Order Payload**: Supports both raw ad-hoc item dimensions/weights and database product SKU references.
- **Audit Logging**: Persists all recommendation requests, space efficiency metrics, and notes in `RecommendationAudit`.
- **Comprehensive Test Coverage**: Tested across unit and integration test cases covering exact fits, rotational fits, oversized orders, overweight orders, cost tie-breakers, and invalid inputs.

## Architecture
The application follows a standard Django MTV (Model-Template-View) pattern augmented with a distinct Service and Engine layer:
- **Models**: `Product`, `Box`, `Order`, `OrderItem`, `RecommendationAudit`.
- **Services**: `RecommendationService` bridges the ORM models and the engine, parsing requests and logging audits.
- **Engine**: `BoxSelectionEngine` handles pure Python computational logic (3D AABB non-overlapping packing) using isolated data structures (`Item`, `BoxCandidate`).
- **Views**: Exposes REST endpoints (`/api/boxes/recommend/`) and renders a simulator UI template (`/`).

## Setup Instructions

### 1. Prerequisites
- Python 3.10+ (Tested on Python 3.12)
- Virtual Environment (`venv`)

### 2. Installation Commands
```bash
# Clone repository and navigate to root
cd ai_box_selection

# Create and activate virtual environment
python -m venv venv

# On Windows:
.\venv\Scripts\activate
# On Linux/macOS:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 3. Database Setup & Migration Commands
```bash
# Apply database migrations
python manage.py migrate

# Seed demonstration box and product catalog
python manage.py seed_data
```

### 4. How to run the server
```bash
# Start local server on port 8000
python manage.py runserver
```
Visit `http://127.0.0.1:8000/` in your browser to access the Simulator UI.

### 5. How to run tests
```bash
# Run the pytest suite
pytest tests/ -v

# Or use Django's test runner
python manage.py test
```

## Recommendation Logic
The core engine employs a **3D Spatial Bin Packing Heuristic** combined with a **4-Tier Multi-Key Sorting Optimization** strategy.
1. **Feasibility Pre-Filters**: Checks overall weight, volume, and individual boundary dimensions.
2. **Spatial Test**: Uses an Axis-Aligned Bounding Box (AABB) packing algorithm evaluating all 6 spatial rotations.
3. **Sorting**: 
   - Tier 1: Lowest Monetary Cost
   - Tier 2: Lowest Wasted Volume
   - Tier 3: Lowest Excess Weight Margin
   - Tier 4: Lexicographical Box Code Tie-breaker

## Limitations
- **Rigid Cuboids Only**: The AABB heuristic assumes all products are perfectly rigid 3D rectangles. It may overestimate the required volume for soft or compressible items (like clothing).
- **Time Complexity**: While robust for typical orders, the recursive DFS packing algorithm has a worst-case exponential time complexity ($O(6^N)$) for highly fragmented orders where items nearly, but do not perfectly, fit.

## API Usage

### Box Recommendation Endpoint
`POST /api/boxes/recommend/`

#### Request Payload
```json
{
  "items": [
    {
      "name": "Custom Laptop",
      "length": 35.0,
      "width": 25.0,
      "height": 3.0,
      "weight": 2.1,
      "quantity": 1
    }
  ]
}
```

#### Successful Response (`HTTP 200 OK`)
```json
{
  "status": "SUCCESS",
  "message": "Recommended 'Medium Standard Box' [BOX-MEDIUM] at $3.00...",
  "recommended_box": {
    "code": "BOX-MEDIUM",
    "name": "Medium Standard Box",
    "cost": 3.0
  }
}
```

## GitHub Actions Information
This project is configured with a continuous integration pipeline (`.github/workflows/ci.yml`). 
On every `push` and `pull_request` to the `main` or `master` branches, GitHub Actions will:
1. Provision Ubuntu runners.
2. Set up Python versions 3.10, 3.11, and 3.12 via a build matrix.
3. Install project dependencies.
4. Run Django framework consistency checks.
5. Execute the complete `pytest` automated test suite to prevent regressions.
