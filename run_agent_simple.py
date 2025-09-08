from python_code_agent.agent import PythonCodeAgent

def main():
    print("Initializing PythonCodeAgent...")
    agent = PythonCodeAgent()
    
    # Simple code generation test
    print("\nGenerating code for: 'Create a function that adds two numbers'")
    
    try:
        result = agent.generate_code(
            requirements=["Create a function that adds two numbers"],
            output_dir="./output",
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
        print(f"\nError:")
        print(str(e))
        
    input("\nPress Enter to exit...")

if __name__ == "__main__":
    main()
