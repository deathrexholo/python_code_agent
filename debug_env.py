import sys
import os

def print_section(title):
    print("\n" + "="*50)
    print(f" {title}")
    print("="*50)

# Print environment information
print_section("Python Environment")
print(f"Python Version: {sys.version}")
print(f"Python Executable: {sys.executable}")
print(f"Working Directory: {os.getcwd()}")

# Check virtual environment
in_venv = (hasattr(sys, 'real_prefix') or 
          (hasattr(sys, 'base_prefix') and sys.base_prefix != sys.prefix))
print(f"Virtual Environment: {'Active' if in_venv else 'Not active'}")

# Check basic imports
print_section("Testing Basic Imports")
try:
    import ast
    print("✓ ast")
except ImportError as e:
    print(f"✗ ast: {e}")

try:
    import unittest
    print("✓ unittest")
except ImportError as e:
    print(f"✗ unittest: {e}")

# Try to import the agent
print_section("Testing Agent Import")
try:
    import python_code_agent
    print("✓ python_code_agent")
    
    try:
        from python_code_agent.agent import PythonCodeAgent
        print("✓ python_code_agent.agent.PythonCodeAgent")
        
        # Try to create an instance
        try:
            agent = PythonCodeAgent()
            print("✓ Successfully created PythonCodeAgent instance")
        except Exception as e:
            print(f"✗ Failed to create PythonCodeAgent: {e}")
            
    except ImportError as e:
        print(f"✗ python_code_agent.agent: {e}")
        
except ImportError as e:
    print(f"✗ python_code_agent: {e}")

# Check Python path
print_section("Python Path")
for path in sys.path:
    print(f"  {path}")

input("\nPress Enter to exit...")
