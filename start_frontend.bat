@echo off
echo Starting AI Testing Agent Frontend...
echo.

cd frontend
call venv\Scripts\activate

echo Frontend running at http://localhost:8501
echo.

streamlit run app.py
