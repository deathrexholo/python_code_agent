#!/usr/bin/env python3

from python_code_agent import PythonCodeAgent

def main():
    agent = PythonCodeAgent()
    
    input_text = "Create a CLI application for file processing with configuration and logging"
    
    # Disable validation and optimization to see the generated code
    agent.update_configuration(enable_validation=False, enable_optimization=False)
    
    try:
        result = agent.generate_code(input_text)
        print("Generated Code:")
        print("=" * 50)
        print(result.source_code)
        print("=" * 50)
        
        # Try to validate
        validation = agent.validate_code(result.source_code)
        print(f"Valid: {validation.is_valid}")
        if not validation.is_valid:
            print("Syntax Errors:")
            for error in validation.syntax_errors:
                print(f"  Line {error.line_number}: {error.message}")
        
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    main()