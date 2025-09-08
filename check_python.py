import sys
import os

print("Python Version:", sys.version)
print("\nPython Path:")
for path in sys.path:
    print(f"  {path}")

print("\nEnvironment Variables:")
for key, value in os.environ.items():
    if 'PYTHON' in key.upper() or 'PATH' in key.upper():
        print(f"{key}: {value}")
