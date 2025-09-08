"""
Unit tests for the TestGenerator class.

This module tests the test generation functionality including
test case creation, test code generation, and template handling.
"""

import unittest
from unittest.mock import Mock, patch
from python_code_agent.testing.test_generator import TestGenerator
from python_code_agent.models import (
    FunctionSpec, ClassSpec, ModuleSpec, Parameter, TestCase
)
from python_code_agent.exceptions import TestGenerationError


class TestTestGenerator(unittest.TestCase):
    """Test cases for TestGenerator class."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.generator = TestGenerator()
        
        # Create sample function spec
        self.sample_function_spec = FunctionSpec(
            name="add_numbers",
            parameters=[
                Parameter(name="a", param_type=int, description="First number"),
                Parameter(name="b", param_type=int, description="Second number")
            ],
            return_type=int,
            docstring="Add two numbers together."
        )
        
        # Create sample class spec
        self.sample_class_spec = ClassSpec(
            name="Calculator",
            methods=[
                FunctionSpec(
                    name="__init__",
                    parameters=[Parameter(name="self")]
                ),
                FunctionSpec(
                    name="add",
                    parameters=[
                        Parameter(name="self"),
                        Parameter(name="x", param_type=int),
                        Parameter(name="y", param_type=int)
                    ],
                    return_type=int
                )
            ],
            docstring="A simple calculator class."
        )
        
        # Create sample module spec
        self.sample_module_spec = ModuleSpec(
            name="math_utils",
            functions=[self.sample_function_spec],
            classes=[self.sample_class_spec],
            docstring="Math utility functions and classes."
        )
    
    def test_init(self):
        """Test TestGenerator initialization."""
        generator = TestGenerator()
        self.assertIsInstance(generator, TestGenerator)
        self.assertIn('function', generator.test_templates)
        self.assertIn('class', generator.test_templates)
        self.assertIn('module', generator.test_templates)
    
    def test_create_test_cases_function(self):
        """Test creating test cases for a function."""
        test_cases = self.generator.create_test_cases(self.sample_function_spec)
        
        self.assertIsInstance(test_cases, list)
        self.assertGreater(len(test_cases), 0)
        
        # Check that we have different types of test cases
        test_names = [tc.name for tc in test_cases]
        self.assertTrue(any("normal" in name for name in test_names))
        
        # Verify test case structure
        for test_case in test_cases:
            self.assertIsInstance(test_case, TestCase)
            self.assertIsInstance(test_case.name, str)
            self.assertIsInstance(test_case.test_function, str)
            self.assertIn("def test_", test_case.test_function)
    
    def test_create_test_cases_with_no_parameters(self):
        """Test creating test cases for a function with no parameters."""
        no_param_spec = FunctionSpec(
            name="get_constant",
            parameters=[],
            return_type=int,
            docstring="Return a constant value."
        )
        
        test_cases = self.generator.create_test_cases(no_param_spec)
        self.assertIsInstance(test_cases, list)
        self.assertGreater(len(test_cases), 0)
    
    def test_generate_unit_tests_function(self):
        """Test generating unit tests for a function."""
        sample_code = '''
def add_numbers(a, b):
    """Add two numbers together."""
    return a + b
'''
        
        test_code = self.generator.generate_unit_tests(sample_code, self.sample_function_spec)
        
        self.assertIsInstance(test_code, str)
        self.assertIn("import unittest", test_code)
        self.assertIn("class TestAddNumbers", test_code)
        self.assertIn("def test_", test_code)
        self.assertIn("unittest.main()", test_code)
    
    def test_generate_unit_tests_class(self):
        """Test generating unit tests for a class."""
        sample_code = '''
class Calculator:
    """A simple calculator class."""
    
    def __init__(self):
        pass
    
    def add(self, x, y):
        return x + y
'''
        
        test_code = self.generator.generate_unit_tests(sample_code, self.sample_class_spec)
        
        self.assertIsInstance(test_code, str)
        self.assertIn("import unittest", test_code)
        self.assertIn("class TestCalculator", test_code)
        self.assertIn("def test_", test_code)
        self.assertIn("unittest.main()", test_code)
    
    def test_generate_unit_tests_module(self):
        """Test generating unit tests for a module."""
        sample_code = '''
"""Math utility functions and classes."""

def add_numbers(a, b):
    """Add two numbers together."""
    return a + b

class Calculator:
    """A simple calculator class."""
    
    def __init__(self):
        pass
    
    def add(self, x, y):
        return x + y
'''
        
        test_code = self.generator.generate_unit_tests(sample_code, self.sample_module_spec)
        
        self.assertIsInstance(test_code, str)
        self.assertIn("import unittest", test_code)
        self.assertIn("class TestMathUtils", test_code)
        self.assertIn("def test_", test_code)
        self.assertIn("unittest.main()", test_code)
    
    def test_generate_unit_tests_unsupported_spec(self):
        """Test error handling for unsupported specification type."""
        with self.assertRaises(TestGenerationError) as context:
            self.generator.generate_unit_tests("code", "invalid_spec")
        
        self.assertIn("Unsupported specification type", str(context.exception))
        self.assertEqual(context.exception.test_type, "unit_test")
    
    def test_create_test_cases_error_handling(self):
        """Test error handling in create_test_cases."""
        # Create a malformed function spec
        bad_spec = Mock()
        bad_spec.name = None  # This should cause an error
        
        with self.assertRaises(TestGenerationError):
            self.generator.create_test_cases(bad_spec)
    
    def test_generate_normal_test_data(self):
        """Test generation of normal test data."""
        parameters = [
            Parameter(name="text", param_type=str),
            Parameter(name="count", param_type=int),
            Parameter(name="flag", param_type=bool, default_value=True)
        ]
        
        test_data = self.generator._generate_normal_test_data(parameters)
        
        self.assertIn("text", test_data)
        self.assertIn("count", test_data)
        self.assertIn("flag", test_data)
        
        self.assertIsInstance(test_data["text"], str)
        self.assertIsInstance(test_data["count"], int)
        self.assertEqual(test_data["flag"], True)  # Should use default value
    
    def test_generate_edge_test_data(self):
        """Test generation of edge case test data."""
        parameters = [
            Parameter(name="text", param_type=str),
            Parameter(name="count", param_type=int),
            Parameter(name="items", param_type=list)
        ]
        
        test_data = self.generator._generate_edge_test_data(parameters)
        
        self.assertIn("text", test_data)
        self.assertIn("count", test_data)
        self.assertIn("items", test_data)
        
        self.assertEqual(test_data["text"], "")
        self.assertEqual(test_data["count"], 0)
        self.assertEqual(test_data["items"], [])
    
    def test_generate_error_test_data(self):
        """Test generation of error case test data."""
        parameters = [
            Parameter(name="text", param_type=str),
            Parameter(name="count", param_type=int)
        ]
        
        test_data = self.generator._generate_error_test_data(parameters)
        
        self.assertIn("text", test_data)
        self.assertIn("count", test_data)
        
        # Should have invalid types
        self.assertIsInstance(test_data["text"], int)  # Invalid for str
        self.assertIsInstance(test_data["count"], str)  # Invalid for int
    
    def test_get_sample_value(self):
        """Test getting sample values for different parameter types."""
        # Test with default value
        param_with_default = Parameter(name="test", default_value="default")
        self.assertEqual(self.generator._get_sample_value(param_with_default), "default")
        
        # Test with string type
        str_param = Parameter(name="text", param_type=str)
        self.assertIsInstance(self.generator._get_sample_value(str_param), str)
        
        # Test with int type
        int_param = Parameter(name="count", param_type=int)
        self.assertIsInstance(self.generator._get_sample_value(int_param), int)
        
        # Test with unknown type
        unknown_param = Parameter(name="unknown")
        self.assertEqual(self.generator._get_sample_value(unknown_param), "test_value")
    
    def test_get_edge_value(self):
        """Test getting edge case values for different parameter types."""
        # Test string type
        str_param = Parameter(name="text", param_type=str)
        self.assertEqual(self.generator._get_edge_value(str_param), "")
        
        # Test int type
        int_param = Parameter(name="count", param_type=int)
        self.assertEqual(self.generator._get_edge_value(int_param), 0)
        
        # Test list type
        list_param = Parameter(name="items", param_type=list)
        self.assertEqual(self.generator._get_edge_value(list_param), [])
    
    def test_get_invalid_value(self):
        """Test getting invalid values for different parameter types."""
        # Test string type (should return non-string)
        str_param = Parameter(name="text", param_type=str)
        invalid_value = self.generator._get_invalid_value(str_param)
        self.assertNotIsInstance(invalid_value, str)
        
        # Test int type (should return non-int)
        int_param = Parameter(name="count", param_type=int)
        invalid_value = self.generator._get_invalid_value(int_param)
        self.assertNotIsInstance(invalid_value, int)
    
    def test_create_test_function(self):
        """Test creating a test function string."""
        test_data = {"a": 1, "b": 2}
        test_function = self.generator._create_test_function(
            "test_example",
            self.sample_function_spec,
            test_data,
            "Test description"
        )
        
        self.assertIn("def test_example(self):", test_function)
        self.assertIn("Test description", test_function)
        self.assertIn("# Arrange", test_function)
        self.assertIn("# Act", test_function)
        self.assertIn("# Assert", test_function)
        self.assertIn("add_numbers(a=1, b=2)", test_function)
    
    def test_create_error_test_function(self):
        """Test creating an error test function string."""
        test_data = {"a": "invalid", "b": "invalid"}
        test_function = self.generator._create_error_test_function(
            "test_error",
            self.sample_function_spec,
            test_data,
            "Error test description"
        )
        
        self.assertIn("def test_error(self):", test_function)
        self.assertIn("Error test description", test_function)
        self.assertIn("with self.assertRaises", test_function)
        self.assertIn("add_numbers(a='invalid', b='invalid')", test_function)
    
    def test_create_init_test(self):
        """Test creating initialization test for a class."""
        init_test = self.generator._create_init_test(self.sample_class_spec)
        
        self.assertIsNotNone(init_test)
        self.assertIn("def test_calculator_initialization", init_test)
        self.assertIn("Calculator()", init_test)
        self.assertIn("self.assertIsInstance", init_test)
    
    def test_create_init_test_no_init_method(self):
        """Test creating initialization test for class without __init__."""
        class_spec_no_init = ClassSpec(
            name="SimpleClass",
            methods=[
                FunctionSpec(name="method1", parameters=[Parameter(name="self")])
            ]
        )
        
        init_test = self.generator._create_init_test(class_spec_no_init)
        self.assertIsNone(init_test)
    
    def test_generate_test_imports(self):
        """Test generating import statements for tests."""
        sample_code = '''
import os
from typing import List
import json

def example_function():
    pass
'''
        
        imports = self.generator._generate_test_imports(sample_code, self.sample_function_spec)
        
        self.assertIn("import unittest", imports)
        self.assertIn("import os", imports)
        self.assertIn("from typing import List", imports)
        self.assertIn("import json", imports)
        self.assertIn("from your_module import add_numbers", imports)
    
    def test_generate_arrange_section(self):
        """Test generating arrange section of tests."""
        test_data = {"a": 1, "b": 2, "text": "hello"}
        arrange_section = self.generator._generate_arrange_section(test_data)
        
        self.assertIn("a = 1", arrange_section)
        self.assertIn("b = 2", arrange_section)
        self.assertIn("text = 'hello'", arrange_section)
    
    def test_generate_arrange_section_empty(self):
        """Test generating arrange section with empty test data."""
        arrange_section = self.generator._generate_arrange_section({})
        self.assertEqual(arrange_section, "pass")
    
    def test_generate_assert_section(self):
        """Test generating assert section of tests."""
        # Test with return type
        assert_section = self.generator._generate_assert_section(
            self.sample_function_spec, {"a": 1, "b": 2}
        )
        self.assertIn("self.assertIsInstance(result, int)", assert_section)
        
        # Test without return type
        no_return_spec = FunctionSpec(name="test_func", parameters=[])
        assert_section = self.generator._generate_assert_section(
            no_return_spec, {}
        )
        self.assertIn("self.assertIsNotNone(result)", assert_section)
    
    def test_templates_exist(self):
        """Test that all required templates exist."""
        self.assertIn('function', self.generator.test_templates)
        self.assertIn('class', self.generator.test_templates)
        self.assertIn('module', self.generator.test_templates)
        
        # Test template formatting
        function_template = self.generator.test_templates['function']
        self.assertIn('{imports}', function_template)
        self.assertIn('{test_class_name}', function_template)
        self.assertIn('{function_name}', function_template)
        self.assertIn('{test_methods}', function_template)
    
    def test_generate_mock_data_basic_types(self):
        """Test generating mock data for basic types."""
        # Test string type
        mock_str = self.generator.generate_mock_data(str)
        self.assertIsInstance(mock_str, str)
        
        # Test int type
        mock_int = self.generator.generate_mock_data(int)
        self.assertIsInstance(mock_int, int)
        
        # Test float type
        mock_float = self.generator.generate_mock_data(float)
        self.assertIsInstance(mock_float, float)
        
        # Test bool type
        mock_bool = self.generator.generate_mock_data(bool)
        self.assertIsInstance(mock_bool, bool)
        
        # Test list type
        mock_list = self.generator.generate_mock_data(list)
        self.assertIsInstance(mock_list, list)
        
        # Test dict type
        mock_dict = self.generator.generate_mock_data(dict)
        self.assertIsInstance(mock_dict, dict)
    
    def test_generate_mock_data_complex_types(self):
        """Test generating mock data for complex types."""
        # Test tuple type
        mock_tuple = self.generator.generate_mock_data(tuple)
        self.assertIsInstance(mock_tuple, tuple)
        
        # Test set type
        mock_set = self.generator.generate_mock_data(set)
        self.assertIsInstance(mock_set, set)
        
        # Test None type
        mock_none = self.generator.generate_mock_data(type(None))
        self.assertIsNone(mock_none)
    
    def test_generate_mock_data_error_handling(self):
        """Test error handling in generate_mock_data."""
        # Patch the internal method to raise an exception
        with patch.object(self.generator, '_generate_mock_data_by_type', side_effect=Exception("Simulated error")):
            with self.assertRaises(TestGenerationError):
                self.generator.generate_mock_data(str)
    
    def test_generate_edge_case_scenarios(self):
        """Test generating edge case scenarios."""
        scenarios = self.generator.generate_edge_case_scenarios(self.sample_function_spec)
        
        self.assertIsInstance(scenarios, list)
        self.assertGreater(len(scenarios), 0)
        
        # Check scenario structure
        for scenario in scenarios:
            self.assertIn('name', scenario)
            self.assertIn('data', scenario)
            self.assertIn('description', scenario)
            self.assertIsInstance(scenario['data'], dict)
    
    def test_generate_edge_case_scenarios_no_params(self):
        """Test generating edge case scenarios for function with no parameters."""
        no_param_spec = FunctionSpec(
            name="get_constant",
            parameters=[],
            return_type=int
        )
        
        scenarios = self.generator.generate_edge_case_scenarios(no_param_spec)
        self.assertIsInstance(scenarios, list)
        # Should still return scenarios even with no parameters
    
    def test_generate_assertion_for_outcome(self):
        """Test generating assertions for different outcome types."""
        # Test None outcome
        assertion = self.generator.generate_assertion_for_outcome(None)
        self.assertEqual(assertion, "self.assertIsNone(result)")
        
        # Test bool outcome
        assertion = self.generator.generate_assertion_for_outcome(True)
        self.assertEqual(assertion, "self.assertEqual(result, True)")
        
        # Test int outcome
        assertion = self.generator.generate_assertion_for_outcome(42)
        self.assertEqual(assertion, "self.assertEqual(result, 42)")
        
        # Test string outcome
        assertion = self.generator.generate_assertion_for_outcome("test")
        self.assertEqual(assertion, "self.assertEqual(result, 'test')")
        
        # Test list outcome
        assertion = self.generator.generate_assertion_for_outcome([1, 2, 3])
        self.assertEqual(assertion, "self.assertEqual(result, [1, 2, 3])")
        
        # Test dict outcome
        assertion = self.generator.generate_assertion_for_outcome({"key": "value"})
        self.assertEqual(assertion, "self.assertEqual(result, {'key': 'value'})")
        
        # Test type outcome
        assertion = self.generator.generate_assertion_for_outcome(str)
        self.assertEqual(assertion, "self.assertIsInstance(result, str)")
        
        # Test custom result variable name
        assertion = self.generator.generate_assertion_for_outcome(42, "output")
        self.assertEqual(assertion, "self.assertEqual(output, 42)")
    
    def test_get_empty_value(self):
        """Test getting empty values for different parameter types."""
        # Test string parameter
        str_param = Parameter(name="text", param_type=str)
        empty_value = self.generator._get_empty_value(str_param)
        self.assertEqual(empty_value, "")
        
        # Test int parameter
        int_param = Parameter(name="count", param_type=int)
        empty_value = self.generator._get_empty_value(int_param)
        self.assertEqual(empty_value, 0)
        
        # Test list parameter
        list_param = Parameter(name="items", param_type=list)
        empty_value = self.generator._get_empty_value(list_param)
        self.assertEqual(empty_value, [])
        
        # Test dict parameter
        dict_param = Parameter(name="data", param_type=dict)
        empty_value = self.generator._get_empty_value(dict_param)
        self.assertEqual(empty_value, {})
        
        # Test parameter without type
        no_type_param = Parameter(name="unknown")
        empty_value = self.generator._get_empty_value(no_type_param)
        self.assertIsNone(empty_value)
    
    def test_get_boundary_value(self):
        """Test getting boundary values for different parameter types."""
        # Test int parameter
        int_param = Parameter(name="count", param_type=int)
        boundary_value = self.generator._get_boundary_value(int_param)
        self.assertEqual(boundary_value, -1)
        
        # Test float parameter
        float_param = Parameter(name="value", param_type=float)
        boundary_value = self.generator._get_boundary_value(float_param)
        self.assertEqual(boundary_value, -0.1)
        
        # Test string parameter
        str_param = Parameter(name="text", param_type=str)
        boundary_value = self.generator._get_boundary_value(str_param)
        self.assertEqual(boundary_value, "a")
        
        # Test parameter without type
        no_type_param = Parameter(name="unknown")
        boundary_value = self.generator._get_boundary_value(no_type_param)
        self.assertIsNone(boundary_value)
    
    def test_get_large_value(self):
        """Test getting large values for different parameter types."""
        # Test int parameter
        int_param = Parameter(name="count", param_type=int)
        large_value = self.generator._get_large_value(int_param)
        self.assertEqual(large_value, 999999)
        
        # Test float parameter
        float_param = Parameter(name="value", param_type=float)
        large_value = self.generator._get_large_value(float_param)
        self.assertEqual(large_value, 999999.999)
        
        # Test string parameter
        str_param = Parameter(name="text", param_type=str)
        large_value = self.generator._get_large_value(str_param)
        self.assertEqual(len(large_value), 1000)
        self.assertTrue(all(c == 'x' for c in large_value))
        
        # Test list parameter
        list_param = Parameter(name="items", param_type=list)
        large_value = self.generator._get_large_value(list_param)
        self.assertEqual(len(large_value), 100)
        self.assertEqual(large_value, list(range(100)))
        
        # Test dict parameter
        dict_param = Parameter(name="data", param_type=dict)
        large_value = self.generator._get_large_value(dict_param)
        self.assertEqual(len(large_value), 50)
        
        # Test parameter without type
        no_type_param = Parameter(name="unknown")
        large_value = self.generator._get_large_value(no_type_param)
        self.assertIsNone(large_value)
    
    def test_generate_mock_data_by_type_datetime(self):
        """Test generating mock data for datetime types."""
        from datetime import datetime, date, time
        
        # Test datetime
        mock_datetime = self.generator._generate_mock_data_by_type(datetime)
        self.assertIsInstance(mock_datetime, datetime)
        
        # Test date
        mock_date = self.generator._generate_mock_data_by_type(date)
        self.assertIsInstance(mock_date, date)
        
        # Test time
        mock_time = self.generator._generate_mock_data_by_type(time)
        self.assertIsInstance(mock_time, time)
    
    def test_generate_mock_data_by_type_typing(self):
        """Test generating mock data for typing module types."""
        from typing import List, Dict, Tuple, Set
        
        # Test typing.List
        mock_list = self.generator._generate_mock_data_by_type(List[str])
        self.assertIsInstance(mock_list, list)
        
        # Test typing.Dict
        mock_dict = self.generator._generate_mock_data_by_type(Dict[str, str])
        self.assertIsInstance(mock_dict, dict)
        
        # Test typing.Tuple
        mock_tuple = self.generator._generate_mock_data_by_type(Tuple[str, str])
        self.assertIsInstance(mock_tuple, tuple)
        
        # Test typing.Set
        mock_set = self.generator._generate_mock_data_by_type(Set[str])
        self.assertIsInstance(mock_set, set)


if __name__ == '__main__':
    unittest.main()