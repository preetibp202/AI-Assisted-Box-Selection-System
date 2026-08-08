# AI-Assisted Box Selection System

Welcome to the AI-Assisted Box Selection System! This project is a web application built using **Python** and **Django**. Its main job is to help warehouse workers figure out the best shipping box to use for a customer's order. 

Instead of guessing which box to use, this system calculates the perfect box based on the size and weight of the items.

---

## 🌟 What This Project Does (Features)

When you are explaining this project, here are the core features you can talk about:

1. **Smart 3D Packing**: The system doesn't just look at total volume. It actually simulates rotating the items in 3D space (length, width, height) to see if they can physically fit inside a box.
2. **Cost Optimization**: If multiple boxes can fit the order, the system always picks the **cheapest** one to save the company money.
3. **Clear Explanations**: If a box is rejected (for example, if it's too small or the order is too heavy), the system tells you *exactly* why it was rejected. 
4. **Interactive UI**: There is a clean web interface where warehouse staff can test out different orders.
5. **REST API**: Other software can talk to this system using a JSON API endpoint.

---

## 🏗️ How It Works (Architecture)

This project uses the standard Django MTV (Model-Template-View) pattern:

- **Database Models (`models.py`)**: Stores our `Product` catalog, available `Box` sizes, and keeps an audit log of every recommendation requested.
- **The Engine (`packer.py`)**: This is where the heavy lifting happens. It contains the math and logic to check if items overlap in 3D space.
- **The Service (`services.py`)**: This connects the Database to the Engine. It reads the API request, gets the data, runs the engine, and formats the response.
- **Views (`views.py`)**: Handles the web pages and API requests.

---

## 🚀 How to Run the Project on Your Computer

If you want to run this code on your machine, just open your terminal (PowerShell or VS Code Terminal) and type these commands in order:

### 1. Set up the Environment
```bash
# Create a virtual environment so we don't mess up your global Python
python -m venv venv

# Activate it (Windows)
.\venv\Scripts\activate
```

### 2. Install Requirements & Setup Database
```bash
# Install Django and testing tools
pip install -r requirements.txt

# Create the database tables
python manage.py migrate

# Load some fake products and boxes into the database so we can test it
python manage.py seed_data
```

### 3. Run the App
```bash
# Start the local web server
python manage.py runserver
```
Now, open your web browser and go to: **http://127.0.0.1:8000/**

---

## 🧪 How to Test the Project

We wrote 31 automated tests to prove the math and logic work perfectly. To run the tests, use this command:
```bash
pytest tests/ -v
```

---

## 🔌 API Usage Example

If you want to ask the system for a box recommendation using code, you can send a `POST` request to `/api/boxes/recommend/`.

**What you send (The Request):**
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

**What you get back (The Response):**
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

## 🛠️ GitHub Actions (CI/CD)
This project includes a `.github/workflows/ci.yml` file. Every time code is pushed to GitHub, GitHub automatically creates a temporary computer, installs Python, and runs all of our tests to make sure we didn't break anything!
