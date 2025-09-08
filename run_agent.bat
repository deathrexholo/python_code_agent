@echo off
echo Setting up Python Code Agent...
echo ===================================

:: Check Python
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ERROR: Python is not installed or not in PATH.
    echo Please install Python 3.8 or later from python.org
    pause
    exit /b 1
)

:: Create virtual environment if it doesn't exist
if not exist .venv (
    echo Creating virtual environment...
    python -m venv .venv
    if %errorlevel% neq 0 (
        echo ERROR: Failed to create virtual environment
        pause
        exit /b 1
    )
)

:: Activate virtual environment
call .venv\Scripts\activate
if %errorlevel% neq 0 (
    echo ERROR: Failed to activate virtual environment
    pause
    exit /b 1
)

:: Install package in development mode
echo Installing dependencies...
pip install -e .
if %errorlevel% neq 0 (
    echo ERROR: Failed to install dependencies
    pause
    exit /b 1
)

:: Run the agent
echo.
echo Starting Python Code Agent...
echo ===================================
python -c "from python_code_agent.agent import PythonCodeAgent; agent = PythonCodeAgent(); print('PythonCodeAgent initialized successfully!')"

:: Keep console open
pause
