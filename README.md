Markdown
# Order & Inventory REST API

A backend REST API built with **FastAPI**, **SQLAlchemy**, and **Pydantic** to manage users, product stock, and transactional order processing with rollback safety.

## Features

- **User Management (`POST /users`, `GET /users/{user_id}/orders`)**: Register users with unique email validation and fetch order history.
- **Inventory Management (`POST /products`, `GET /products`)**: Create products with unique SKUs, paginate results, and filter in-stock items.
- **Transactional Order Processing (`POST /orders`)**: Validates user and product availability, deducts stock, calculates order totals, and rolls back changes on errors.

## Tech Stack

- Python
- FastAPI
- SQLAlchemy
- Pydantic
- SQLite
- Uvicorn
- Pytest

## Setup & Run

```bash
pip install -r requirements.txt
uvicorn app.main:app --reload
