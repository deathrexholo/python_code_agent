@echo off
echo Checking Python environment...
echo.
echo Python version:
python --version
echo.
echo Python path:
where python
echo.
echo Running a simple Python command:
python -c "import sys; print('Python executable:', sys.executable); print('Python version:', sys.version)"
echo.
echo Running a simple test:
python -c "import unittest; print('unittest module found at:', unittest.__file__ if hasattr(unittest, '__file__') else 'built-in')"
echo.
echo Contents of tests directory:
dir /b tests\test_*.py
echo.
pause
