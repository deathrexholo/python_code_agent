"""
Check if all required imports are working
"""

import sys
import os

def print_section(title):
    print("\n" + "="*50)
    print(f" {title}")
    print("="*50)

def check_import(module_name):
    try:
        __import__(module_name)
        print(f"✓ {module_name}")
        return True
    except ImportError as e:
        print(f"✗ {module_name}: {str(e)}")
        return False
    except Exception as e:
        print(f"✗ {module_name} (unexpected error): {str(e)}")
        return False

def main():
    print_section("Python Environment")
    print(f"Python Version: {sys.version}")
    print(f"Python Executable: {sys.executable}")
    print(f"Working Directory: {os.getcwd()}")
    
    # Check if running in virtual environment
    in_venv = (hasattr(sys, 'real_prefix') or 
              (hasattr(sys, 'base_prefix') and sys.base_prefix != sys.prefix))
    print(f"Virtual Environment: {'Active' if in_venv else 'Not active'}")
    
    print_section("Checking Core Dependencies")
    core_modules = [
        'ast',
        'typing',
        'logging',
        'unittest',
        'pytest',
        'black',
        'flake8',
        'mypy'
    ]
    
    for module in core_modules:
        check_import(module)
    
    print_section("Checking Project Modules")
    project_modules = [
        'python_code_agent',
        'python_code_agent.agent',
        'python_code_agent.models',
        'python_code_agent.parser.requirement_parser',
        'python_code_agent.generator.code_generator'
    ]
    
    for module in project_modules:
        check_import(module)
    
    print_section("Environment Check Complete")
    print("\nIf you see any '✗' symbols above, those modules failed to import.")
    print("Make sure all required dependencies are installed with 'pip install -e .'")

if __name__ == "__main__":
    main()
    input("\nPress Enter to exit...")
