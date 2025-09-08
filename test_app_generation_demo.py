"""
Demo script to test application generation functionality.
"""

from python_code_agent.agent import PythonCodeAgent

def main():
    """Test application generation with a simple example."""
    try:
        # Create agent
        agent = PythonCodeAgent()
        
        # Test application generation
        description = "Create a simple calculator application with add, subtract, multiply and divide functions"
        
        print("Generating application...")
        print(f"Description: {description}")
        print("-" * 50)
        
        result = agent.generate_application(description)
        
        print(f"Generated {len(result)} files:")
        for filename in result.keys():
            print(f"  - {filename}")
        
        print("\nSample file content (main.py):")
        if "main.py" in result:
            print(result["main.py"][:500] + "..." if len(result["main.py"]) > 500 else result["main.py"])
        
        print("\nApplication generation completed successfully!")
        
    except Exception as e:
        print(f"Application generation failed: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()