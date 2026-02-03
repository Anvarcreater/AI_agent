@echo off
echo ========================================
echo AI Testing Agent - Quick Start
echo ========================================
echo.

echo [1/4] Checking Python installation...
python --version
if %errorlevel% neq 0 (
    echo ERROR: Python is not installed or not in PATH
    pause
    exit /b 1
)
echo.

echo [2/4] Setting up Backend...
cd backend
if not exist "venv" (
    echo Creating virtual environment...
    python -m venv venv
)

echo Activating virtual environment...
call venv\Scripts\activate

echo Installing backend dependencies...
pip install -r requirements.txt --quiet

echo Copying environment file...
if not exist ".env" (
    copy .env.example .env
    echo.
    echo IMPORTANT: Please edit backend\.env and set your SECRET_KEY and ENCRYPTION_KEY
    echo.
)

cd ..
echo.

echo [3/4] Setting up Frontend...
cd frontend
if not exist "venv" (
    echo Creating virtual environment...
    python -m venv venv
)

echo Activating virtual environment...
call venv\Scripts\activate

echo Installing frontend dependencies...
pip install -r requirements.txt --quiet

cd ..
echo.

echo [4/4] Setup Complete!
echo.
echo ========================================
echo Next Steps:
echo ========================================
echo 1. Edit backend\.env file with your configuration
echo 2. Run start_backend.bat in one terminal
echo 3. Run start_frontend.bat in another terminal
echo 4. Open http://localhost:8501 in your browser
echo 5. Configure your API keys in Settings
echo ========================================
echo.
pause
