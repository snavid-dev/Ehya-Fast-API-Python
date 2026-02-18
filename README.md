# EHIA Clinic Management System - Backend

This is the FastAPI backend for the EHIA Clinic Management System.

## 🚀 How to Run the Project

### 1. Using Docker (Recommended)
This is the easiest way to get everything running including the database.

**Prerequisites:**
- [Docker Desktop](https://www.docker.com/products/docker-desktop/) installed and running.

**Steps:**
1.  **Clone the repository** (if you haven't already).
2.  **Run with Docker Compose:**
    ```bash
    docker-compose up --build
    ```
3.  **Access the API:**
    - API Root: [http://localhost:8000/](http://localhost:8000/)
    - **Swagger Documentation**: [http://localhost:8000/docs](http://localhost:8000/docs)
    - Redoc Documentation: [http://localhost:8000/redoc](http://localhost:8000/redoc)

---

### 2. Manual Local Development
If you prefer to run it without Docker (requires a local PostgreSQL 16 instance).

**Steps:**
1.  **Create a Virtual Environment:**
    ```bash
    python -m venv venv
    ```
2.  **Activate it:**
    - Windows: `venv\Scripts\activate`
    - Linux/Mac: `source venv/bin/activate`
3.  **Install Dependencies:**
    ```bash
    pip install -e .
    ```
4.  **Configure `.env`:**
    Update your `.env` file with your local database credentials (host, user, password).
5.  **Run the Application:**
    ```bash
    uvicorn app.main:app --reload
    ```

---

## 🛠 Tech Stack
- **Python 3.12**
- **FastAPI**: Modern, fast (high-performance) web framework.
- **SQLModel**: Pydantic + SQLAlchemy for database models.
- **PostgreSQL 16**: Relational database.
- **Docker & Docker Compose**: Containerization.
- **PyJWT**: Token-based authentication.

## 🔐 Authentication
The system uses **JWT (JSON Web Tokens)**.
- To login, use the `POST /api/v1/auth/login/access-token` endpoint.
- Provide `username` and `password` as `form-data`.
- The returned `access_token` should be sent in the `Authorization` header as `Bearer <token>` for protected routes.

---

## 📂 Project Structure
- `app/api/v1/`: API route handlers.
- `app/core/`: Configuration, security, and database session management.
- `app/models/`: SQLModel database models.
- `app/services/`: Business logic.
- `app/main.py`: Application entry point.
