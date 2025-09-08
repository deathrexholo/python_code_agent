import sys
import os

print("Python executable:", sys.executable)
print("Python version:", sys.version)
print("Current working directory:", os.getcwd())
print("\nPython path:")
for path in sys.path:
    print(f"  {path}")

# Try to import a standard library module
try:
    import unittest
    print("\nunittest module found at:", unittest.__file__)
except ImportError as e:
    print("\nError importing unittest:", e)

# Try to list the tests directory
try:
    print("\nContents of tests directory:")
    for item in os.listdir('tests'):
        print(f"  {item}")
except Exception as e:
    print("\nError listing tests directory:", e)
