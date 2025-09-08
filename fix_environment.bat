@echo off
echo ===== Python Environment Diagnostic =====
echo.

echo [1/5] Checking Python installation...
python --version
if %errorlevel% neq 0 (
    echo ERROR: Python is not in the system PATH or not installed.
    echo Please install Python 3.8 or later and add it to your system PATH.
    pause
    exit /b 1
)

echo.
echo [2/5] Checking pip installation...
pip --version
if %errorlevel% neq 0 (
    echo ERROR: pip is not installed or not in PATH.
    echo Please ensure pip is installed with your Python installation.
    pause
    exit /b 1
)

echo.
echo [3/5] Creating virtual environment...
python -m venv .venv
if %errorlevel% neq 0 (
    echo ERROR: Failed to create virtual environment.
    pause
    exit /b 1
)

call .venv\Scripts\activate
if %errorlevel% neq 0 (
    echo ERROR: Failed to activate virtual environment.
    pause
    exit /b 1
)

echo.
echo [4/5] Installing dependencies...
pip install -e .
if %errorlevel% neq 0 (
    echo ERROR: Failed to install dependencies.
    pause
    exit /b 1
)

echo.
echo [5/5] Verifying installation...
python -c "import python_code_agent; print(f'Successfully imported python_code_agent from', python_code_agent.__file__)"
if %errorlevel% neq 0 (
    echo ERROR: Failed to import python_code_agent.
    pause
    exit /b 1
)

echo.
echo ===== Environment Setup Complete =====
echo.
echo To activate the virtual environment, run:
echo .\.venv\Scripts\activate

echo.
echo To run the test script:
echo python test_agent.py

pause
