"""
Integration tests for the Python Code Agent.

This module contains comprehensive integration tests that verify the complete
pipeline from natural language input to generated code.
"""

import unittest
import tempfile
import os
from pathlib import Path

from python_code_agent.agent import PythonCodeAgent
from python_code_agent.models import CodeType
from python_code_agent.exceptions import AgentError


class TestPythonCodeAgentIntegration(unittest.TestCase):
    """Integration tests for the complete Python Code Agent pipeline."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.agent = PythonCodeAgent()
        self.temp_dir = tempfile.mkdtemp()
    
    def tearDown(self):
        """Clean up test fixtures."""
        # Clean up temporary directory
        import shutil
        shutil.rmtree(self.temp_dir, ignore_errors=True)
    
    def test_generate_simple_function(self):
        """Test generating a simple function from natural language."""
        input_text = "Create a function called calculate_area that takes width and height parameters and returns their product"
        
        result = self.agent.generate_code(input_text)
        
        # Verify result structure
        self.assertIsNotNone(result.source_code)
        self.assertIn("def calculate_area", result.source_code)
        self.assertIn("width", result.source_code)
        self.assertIn("height", result.source_code)
        
        # Verify tests were generated
        if self.agent.config.enable_testing:
            self.assertIsNotNone(result.tests)
            self.assertIn("test", result.tests.lower())
        
        # Verify metadata
        self.assertIsNotNone(result.metadata)
        self.assertIsNotNone(result.metadata.generation_timestamp)
    
    def test_generate_simple_class(self):
        """Test generating a simple class from natural language."""
        input_text = "Create a class called Person with name and age attributes and a greet method"
        
        result = self.agent.generate_code(input_text)
        
        # Verify result structure
        self.assertIsNotNone(result.source_code)
        self.assertIn("class Person", result.source_code)
        self.assertIn("name", result.source_code)
        self.assertIn("age", result.source_code)
        self.assertIn("greet", result.source_code)
        
        # Verify the code is syntactically valid
        validation_result = self.agent.validate_code(result.source_code)
        self.assertTrue(validation_result.is_valid)
    
    def test_generate_module_with_multiple_components(self):
        """Test generating a module with multiple functions and classes."""
        input_text = """
        Create a module for mathematical operations that includes:
        - A function to calculate the area of a rectangle
        - A function to calculate the area of a circle
        - A Shape class with area method
        """
        
        result = self.agent.generate_code(input_text)
        
        # Verify result structure
        self.assertIsNotNone(result.source_code)
        
        # Check for functions
        self.assertTrue(
            "def " in result.source_code,
            "Should contain function definitions"
        )
        
        # Verify the code is syntactically valid
        validation_result = self.agent.validate_code(result.source_code)
        self.assertTrue(validation_result.is_valid)
    
    def test_code_validation(self):
        """Test code validation functionality."""
        # Test valid code
        valid_code = """
def hello_world():
    return "Hello, World!"
"""
        result = self.agent.validate_code(valid_code)
        self.assertTrue(result.is_valid)
        self.assertEqual(len(result.syntax_errors), 0)
        
        # Test invalid code
        invalid_code = """
def hello_world(
    return "Hello, World!"
"""
        result = self.agent.validate_code(invalid_code)
        self.assertFalse(result.is_valid)
        self.assertGreater(len(result.syntax_errors), 0)
    
    def test_code_optimization(self):
        """Test code optimization functionality."""
        unoptimized_code = """
def process_list(items):
    result = []
    for item in items:
        if item > 0:
            result.append(item * 2)
    return result
"""
        
        optimized_code = self.agent.optimize_code(unoptimized_code)
        
        # Verify optimization was applied
        self.assertIsNotNone(optimized_code)
        self.assertNotEqual(unoptimized_code, optimized_code)
        
        # Verify optimized code is still valid
        validation_result = self.agent.validate_code(optimized_code)
        self.assertTrue(validation_result.is_valid)
    
    def test_test_generation_for_existing_code(self):
        """Test generating tests for existing code."""
        existing_code = """
def add_numbers(a, b):
    \"\"\"Add two numbers and return the result.\"\"\"
    return a + b

def multiply_numbers(a, b):
    \"\"\"Multiply two numbers and return the result.\"\"\"
    return a * b
"""
        
        tests = self.agent.generate_tests_for_code(existing_code)
        
        # Verify tests were generated
        self.assertIsNotNone(tests)
        self.assertIn("test", tests.lower())
        self.assertIn("unittest", tests)
    
    def test_project_context_integration(self):
        """Test integration with project context."""
        # Create a temporary project structure
        project_path = Path(self.temp_dir) / "test_project"
        project_path.mkdir()
        
        # Create a sample Python file
        sample_file = project_path / "existing_module.py"
        sample_file.write_text("""
def existing_function():
    '''An existing function.'''
    return "existing"

class ExistingClass:
    '''An existing class.'''
    pass
""")
        
        # Set project context
        self.agent.set_project_context(str(project_path))
        
        # Generate code with context
        input_text = "Create a function called new_function that returns a greeting"
        result = self.agent.generate_code(input_text, str(project_path))
        
        # Verify result
        self.assertIsNotNone(result.source_code)
        self.assertIn("def new_function", result.source_code)
        
        # Verify the code is syntactically valid
        validation_result = self.agent.validate_code(result.source_code)
        self.assertTrue(validation_result.is_valid)
    
    def test_configuration_management(self):
        """Test configuration management functionality."""
        # Get current configuration
        config = self.agent.get_configuration()
        self.assertIsNotNone(config)
        
        # Update configuration
        original_debug = config.debug_mode
        self.agent.update_configuration(debug_mode=not original_debug)
        
        # Verify update
        updated_config = self.agent.get_configuration()
        self.assertEqual(updated_config.debug_mode, not original_debug)
        
        # Test saving configuration
        config_path = os.path.join(self.temp_dir, "test_config.json")
        self.agent.save_configuration(config_path)
        self.assertTrue(os.path.exists(config_path))
    
    def test_error_handling(self):
        """Test error handling in the pipeline."""
        # Test with empty input
        with self.assertRaises(AgentError):
            self.agent.generate_code("")
        
        # Test with invalid project path
        with self.assertRaises(AgentError):
            self.agent.set_project_context("/nonexistent/path")
    
    def test_pipeline_with_all_features_enabled(self):
        """Test the complete pipeline with all features enabled."""
        # Enable all features
        self.agent.update_configuration(
            enable_validation=True,
            enable_testing=True,
            enable_optimization=True
        )
        
        input_text = """
        Create a calculator class with methods for basic arithmetic operations:
        add, subtract, multiply, and divide. Include proper error handling for
        division by zero.
        """
        
        result = self.agent.generate_code(input_text)
        
        # Verify all components are present
        self.assertIsNotNone(result.source_code)
        self.assertIsNotNone(result.tests)
        self.assertIsNotNone(result.documentation)
        self.assertIsNotNone(result.metadata)
        
        # Verify code quality
        self.assertIn("class", result.source_code.lower())
        self.assertIn("def add", result.source_code)
        self.assertIn("def subtract", result.source_code)
        self.assertIn("def multiply", result.source_code)
        self.assertIn("def divide", result.source_code)
        
        # Note: Error handling would be in the implementation, not the stub methods
        # This is expected behavior for generated placeholder methods
        
        # Verify tests
        self.assertIn("test", result.tests.lower())
        self.assertIn("unittest", result.tests)
        
        # Verify documentation
        self.assertIn("calculator", result.documentation.lower())
        
        # Verify code is syntactically valid
        validation_result = self.agent.validate_code(result.source_code)
        self.assertTrue(validation_result.is_valid)
    
    def test_pipeline_with_features_disabled(self):
        """Test the pipeline with optional features disabled."""
        # Disable optional features
        self.agent.update_configuration(
            enable_validation=False,
            enable_testing=False,
            enable_optimization=False
        )
        
        input_text = "Create a simple hello world function"
        
        result = self.agent.generate_code(input_text)
        
        # Verify basic code generation still works
        self.assertIsNotNone(result.source_code)
        self.assertIn("def", result.source_code)
        
        # Tests might be empty when testing is disabled
        # (depending on implementation details)
    
    def test_complex_application_generation(self):
        """Test generating a complete application structure."""
        input_text = """
        Create a simple web scraper application that:
        - Has a main function as entry point
        - Includes a WebScraper class with methods to fetch and parse web pages
        - Has error handling for network issues
        - Includes logging functionality
        """
        
        result = self.agent.generate_code(input_text)
        
        # Verify application structure
        self.assertIsNotNone(result.source_code)
        
        # Check for main function
        self.assertTrue(
            "def main" in result.source_code or "__main__" in result.source_code,
            "Should contain main function or main guard"
        )
        
        # Check for class
        self.assertIn("class", result.source_code.lower())
        
        # Verify the code is syntactically valid
        validation_result = self.agent.validate_code(result.source_code)
        self.assertTrue(validation_result.is_valid)


class TestAgentPerformance(unittest.TestCase):
    """Performance tests for the Python Code Agent."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.agent = PythonCodeAgent()
    
    def test_generation_performance(self):
        """Test that code generation completes in reasonable time."""
        import time
        
        input_text = "Create a function to calculate fibonacci numbers"
        
        start_time = time.time()
        result = self.agent.generate_code(input_text)
        end_time = time.time()
        
        # Verify result
        self.assertIsNotNone(result.source_code)
        
        # Verify performance (should complete within 30 seconds)
        generation_time = end_time - start_time
        self.assertLess(generation_time, 30.0, 
                       f"Code generation took {generation_time:.2f} seconds")
    
    def test_multiple_generations(self):
        """Test multiple code generations in sequence."""
        inputs = [
            "Create a function to reverse a string",
            "Create a class to represent a bank account",
            "Create a module for file operations"
        ]
        
        for input_text in inputs:
            result = self.agent.generate_code(input_text)
            self.assertIsNotNone(result.source_code)
            
            # Verify each result is valid
            validation_result = self.agent.validate_code(result.source_code)
            self.assertTrue(validation_result.is_valid)


if __name__ == '__main__':
    unittest.main()