# Order & Inventory REST API

Backend REST API built with **FastAPI**, **SQLAlchemy**, and **Pydantic** for user management, inventory tracking, and ACID-compliant order processing with rollback safety.

## Tech Stack
- Python
- FastAPI
- SQLAlchemy
- Pydantic
- SQLite
- Uvicorn
- Pytest

## Run
```bash
pip install -r requirements.txt
python -m uvicorn app.main:app --reload
```

## Test
```bash
python -m pytest
```
