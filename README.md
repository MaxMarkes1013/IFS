# IFS QA Automation Engineer – API Test Suite (Python)

Automated API tests for the JSONPlaceholder REST API:
https://jsonplaceholder.typicode.com

This project implements a clean and maintainable API test framework in **Python + pytest**,
covering the required endpoints and the live coding extensions.

## Covered Functionality

### Core Requirements
- GET /posts – validate status code, response count (100), and schema
- GET /posts/{id} – validate specific post and 404 for non-existing ID
- POST /posts – validate 201 and returned payload
- PUT /posts/{id} – validate update response
- DELETE /posts/{id} – validate 200 response
---

# Tech Stack

- Python 3.11+
- pytest
- requests
- pydantic (schema validation)

Optional:
- allure-pytest (reporting)

---

# Project Structure
ifs_api_tests/
src/
config.py
http_client.py
logger.py
models.py
tests/
conftest.py
test_posts.py
test_users_and_filters.py
requirements.txt
pytest.ini
README.md

---

# Setup

## 1. Clone repository

```bash```
git clone https://github.com/<your-username>/<repo-name>.git
cd <repo-name>

## 2. Create virtual environment

python -m venv .venv
source .venv/bin/activate

python -m venv .venv
.\.venv\Scripts\Activate.ps1

## 3. Install dependencies

pip install -r requirements.txt