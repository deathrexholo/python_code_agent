@echo off
echo ===== Quick Environment Check =====
echo.

echo [1/3] Checking Python...
python --version
if %errorlevel% neq 0 (
    echo ERROR: Python is not in PATH or not installed.
    pause
    exit /b 1
)

echo.
echo [2/3] Checking Python path...
python -c "import sys; print('\n'.join(sys.path))"
if %errorlevel% neq 0 (
    echo ERROR: Failed to check Python path.
    pause
    exit /b 1
)

echo.
echo [3/3] Testing basic imports...
python -c "import sys; print('Python version:', sys.version); print('Executable:', sys.executable); print('Current directory:', __import__('os').getcwd())"
if %errorlevel% neq 0 (
    echo ERROR: Basic Python test failed.
    pause
    exit /b 1
)

echo.
echo ===== Environment Check Complete =====
pause
