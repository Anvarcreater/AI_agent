@echo off
echo Starting AI Testing Agent Backend...
echo.

cd backend
call venv\Scripts\activate

echo Backend running at http://localhost:8000
echo API Documentation at http://localhost:8000/docs
echo.

python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
