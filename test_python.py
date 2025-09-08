import sys
import os

def main():
    print("===== Python Environment Test =====\n")
    
    # Basic Python info
    print("Python Version:", sys.version)
    print("Python Executable:", sys.executable)
    print("Working Directory:", os.getcwd())
    
    # Check virtual environment
    is_venv = (hasattr(sys, 'real_prefix') or 
              (hasattr(sys, 'base_prefix') and sys.base_prefix != sys.prefix))
    print("\nVirtual Environment:", "Active" if is_venv else "Not active")
    
    # Check basic imports
    print("\nTesting imports:")
    try:
        import unittest
        print("  - unittest: OK")
    except ImportError:
        print("  - unittest: FAILED")
        
    try:
        import ast
        print("  - ast: OK")
    except ImportError:
        print("  - ast: FAILED")
        
    print("\nEnvironment check complete!")

if __name__ == "__main__":
    main()
