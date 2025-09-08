"""
Simple test script for Python Code Agent
"""

import sys
import os

# Add the current directory to Python path
sys.path.insert(0, os.path.abspath('.'))

try:
    print("Testing Python Code Agent...")
    
    # Try importing the agent
    from python_code_agent.agent import PythonCodeAgent
    
    # Initialize the agent
    print("Initializing PythonCodeAgent...")
    agent = PythonCodeAgent()
    
    # Test a simple code generation
    print("\nTesting code generation...")
    test_requirement = "Create a function that adds two numbers"
    print(f"Requirement: {test_requirement}")
    
    # Generate code
    result = agent.generate_code(
        requirements=[test_requirement],
        output_dir="./test_output",
        project_name="test_project"
    )
    
    print("\nGeneration completed!")
    if 'generated_files' in result:
        print("\nGenerated files:")
        for file_info in result['generated_files']:
            print(f"- {file_info.get('path', 'unknown')}")
    else:
        print("\nNo files were generated.")
        print("Result:", result)
        
except Exception as e:
    print(f"\nError: {str(e)}")
    import traceback
    traceback.print_exc()
    
    print("\nPython Path:")
    for path in sys.path:
        print(f"  {path}")

input("\nPress Enter to exit...")
