# FastAPI Auth Demo with Streamlit UI

This project demonstrates a secure authentication system using FastAPI (Backend) and Streamlit (Frontend).

## Features
- **FastAPI Backend**: Uses OAuth2 with Password (and Hashing), JWT tokens for authentication.
- **Streamlit Frontend**: A clean UI to log in, maintain session state, and access protected endpoints.
- **Security**: Passwords are hashed using Argon2 (via `pwdlib`).

## Prerequisites
- Python 3.10+

## Installation

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## How to Run

You need to run the **Backend** and **Frontend** in separate terminal windows.

### 1. Start the Backend (API)
This runs the FastAPI server on `http://127.0.0.1:8000`.

```bash
uvicorn example:app --reload
```
*Note: Ensure you are in the `api` directory or adjust the command to `uvicorn api.example:app --reload` if running from the root.*

### 2. Start the Frontend (UI)
This runs the Streamlit app which connects to the backend.

```bash
streamlit run ui.py
```
*Note: Ensure you are in the `api` directory or adjust the command to `streamlit run api/ui.py` if running from the root.*

## Usage

1. Open the Streamlit URL provided in the terminal (usually `http://localhost:8501`).
2. Log in with the default test credentials:
   - **Username**: `johndoe`
   - **Password**: `secret`
3. Once logged in, you can access the protected "Home Page" and test the API connection.
