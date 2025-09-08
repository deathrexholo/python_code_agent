"""
Test generator for creating unit tests.

This module contains the TestGenerator class for generating comprehensive
unit tests for Python code based on specifications.
"""

import ast
import re
from typing import List, Any, Dict, Optional, Union
from ..models import TestCase, FunctionSpec, ClassSpec, ModuleSpec, Parameter
from ..exceptions import TestGenerationError


class TestGenerator:
    """
    Generator for creating unit tests for generated code.
    
    This class analyzes code specifications and generates comprehensive
    unit tests including normal cases, edge cases, and error conditions.
    """
    
    def __init__(self):
        """Initialize the test generator with default templates."""
        self.test_templates = {
            'function': self._get_function_test_template(),
            'class': self._get_class_test_template(),
            'module': self._get_module_test_template()
        }
    
    def generate_unit_tests(self, code: str, spec: Union[FunctionSpec, ClassSpec, ModuleSpec]) -> str:
        """
        Generate unit tests for the given code.
        
        Args:
            code: The code to generate tests for
            spec: Specification used to generate the code
            
        Returns:
            str: Generated test code
            
        Raises:
            TestGenerationError: If test generation fails
        """
        try:
            if isinstance(spec, FunctionSpec):
                return self._generate_function_tests(code, spec)
            elif isinstance(spec, ClassSpec):
                return self._generate_class_tests(code, spec)
            elif isinstance(spec, ModuleSpec):
                return self._generate_module_tests(code, spec)
            else:
                raise TestGenerationError(
                    f"Unsupported specification type: {type(spec)}",
                    test_type="unit_test",
                    target_code=code[:200] + "..." if len(code) > 200 else code
                )
        except Exception as e:
            if isinstance(e, TestGenerationError):
                raise
            raise TestGenerationError(
                f"Failed to generate unit tests: {str(e)}",
                test_type="unit_test",
                target_code=code[:200] + "..." if len(code) > 200 else code
            )
    
    def create_test_cases(self, function_spec: FunctionSpec) -> List[TestCase]:
        """
        Create test cases for a function specification.
        
        Args:
            function_spec: The function specification
            
        Returns:
            List[TestCase]: Generated test cases
        """
        test_cases = []
        
        try:
            # Generate normal case tests
            normal_cases = self._create_normal_test_cases(function_spec)
            test_cases.extend(normal_cases)
            
            # Generate edge case tests
            edge_cases = self._create_edge_test_cases(function_spec)
            test_cases.extend(edge_cases)
            
            # Generate error case tests
            error_cases = self._create_error_test_cases(function_spec)
            test_cases.extend(error_cases)
            
            return test_cases
            
        except Exception as e:
            raise TestGenerationError(
                f"Failed to create test cases for function '{function_spec.name}': {str(e)}",
                test_type="test_cases",
                target_code=function_spec.name
            )
    
    def _generate_function_tests(self, code: str, spec: FunctionSpec) -> str:
        """Generate tests for a function."""
        test_cases = self.create_test_cases(spec)
        
        imports = self._generate_test_imports(code, spec)
        test_class_name = f"Test{spec.name.title().replace('_', '')}"
        
        test_methods = []
        for test_case in test_cases:
            test_methods.append(test_case.test_function)
        
        template = self.test_templates['function']
        return template.format(
            imports=imports,
            test_class_name=test_class_name,
            function_name=spec.name,
            test_methods='\n\n'.join(test_methods)
        )
    
    def _generate_class_tests(self, code: str, spec: ClassSpec) -> str:
        """Generate tests for a class."""
        imports = self._generate_test_imports(code, spec)
        test_class_name = f"Test{spec.name}"
        
        # Generate tests for each method
        test_methods = []
        
        # Test class instantiation
        init_test = self._create_init_test(spec)
        if init_test:
            test_methods.append(init_test)
        
        # Test each method
        for method_spec in spec.methods:
            if method_spec.name != '__init__':
                method_tests = self.create_test_cases(method_spec)
                for test_case in method_tests:
                    test_methods.append(test_case.test_function)
        
        template = self.test_templates['class']
        return template.format(
            imports=imports,
            test_class_name=test_class_name,
            class_name=spec.name,
            test_methods='\n\n'.join(test_methods)
        )
    
    def _generate_module_tests(self, code: str, spec: ModuleSpec) -> str:
        """Generate tests for a module."""
        imports = self._generate_test_imports(code, spec)
        
        test_methods = []
        
        # Generate tests for module functions
        for func_spec in spec.functions:
            func_tests = self.create_test_cases(func_spec)
            for test_case in func_tests:
                test_methods.append(test_case.test_function)
        
        # Generate tests for module classes (simplified approach)
        for class_spec in spec.classes:
            test_methods.append(f"    # Tests for {class_spec.name} class")
            
            # Test class instantiation
            init_test = self._create_init_test(class_spec)
            if init_test:
                test_methods.append(init_test)
            
            # Test each method
            for method_spec in class_spec.methods:
                if method_spec.name != '__init__':
                    method_tests = self.create_test_cases(method_spec)
                    for test_case in method_tests:
                        test_methods.append(test_case.test_function)
        
        template = self.test_templates['module']
        module_name_title = spec.name.title().replace('_', '')
        return template.format(
            imports=imports,
            module_name_title=module_name_title,
            module_name=spec.name,
            test_methods='\n\n'.join(test_methods)
        )
    
    def _create_normal_test_cases(self, function_spec: FunctionSpec) -> List[TestCase]:
        """Create normal/happy path test cases."""
        test_cases = []
        
        # Basic functionality test
        test_name = f"test_{function_spec.name}_normal_case"
        test_data = self._generate_normal_test_data(function_spec.parameters)
        
        test_function = self._create_test_function(
            test_name,
            function_spec,
            test_data,
            "Normal case test"
        )
        
        test_cases.append(TestCase(
            name=test_name,
            test_function=test_function,
            test_data=test_data,
            description="Test normal functionality"
        ))
        
        return test_cases
    
    def _create_edge_test_cases(self, function_spec: FunctionSpec) -> List[TestCase]:
        """Create edge case test cases."""
        test_cases = []
        
        try:
            # Generate comprehensive edge case scenarios
            edge_scenarios = self.generate_edge_case_scenarios(function_spec)
            
            for scenario in edge_scenarios:
                test_name = f"test_{function_spec.name}_{scenario['name']}"
                test_data = scenario['data']
                
                test_function = self._create_test_function(
                    test_name,
                    function_spec,
                    test_data,
                    scenario['description']
                )
                
                test_cases.append(TestCase(
                    name=test_name,
                    test_function=test_function,
                    test_data=test_data,
                    description=scenario['description']
                ))
            
            # Fallback to original method if no scenarios generated
            if not test_cases and function_spec.parameters:
                test_name = f"test_{function_spec.name}_empty_params"
                test_data = self._generate_edge_test_data(function_spec.parameters)
                
                test_function = self._create_test_function(
                    test_name,
                    function_spec,
                    test_data,
                    "Edge case test with empty/None parameters"
                )
                
                test_cases.append(TestCase(
                    name=test_name,
                    test_function=test_function,
                    test_data=test_data,
                    description="Test with edge case parameters"
                ))
        
        except Exception as e:
            # Fallback to simple edge case if advanced generation fails
            if function_spec.parameters:
                test_name = f"test_{function_spec.name}_edge_case"
                test_data = self._generate_edge_test_data(function_spec.parameters)
                
                test_function = self._create_test_function(
                    test_name,
                    function_spec,
                    test_data,
                    "Edge case test"
                )
                
                test_cases.append(TestCase(
                    name=test_name,
                    test_function=test_function,
                    test_data=test_data,
                    description="Test with edge case parameters"
                ))
        
        return test_cases
    
    def _create_error_test_cases(self, function_spec: FunctionSpec) -> List[TestCase]:
        """Create error condition test cases."""
        test_cases = []
        
        # Invalid parameter type tests
        if function_spec.parameters:
            test_name = f"test_{function_spec.name}_invalid_params"
            test_data = self._generate_error_test_data(function_spec.parameters)
            
            test_function = self._create_error_test_function(
                test_name,
                function_spec,
                test_data,
                "Test error handling with invalid parameters"
            )
            
            test_cases.append(TestCase(
                name=test_name,
                test_function=test_function,
                test_data=test_data,
                description="Test error handling"
            ))
        
        return test_cases
    
    def _create_test_function(self, test_name: str, function_spec: FunctionSpec, 
                            test_data: Dict[str, Any], description: str) -> str:
        """Create a test function string."""
        params = ', '.join([f"{k}={repr(v)}" for k, v in test_data.items()])
        
        return f'''    def {test_name}(self):
        """{description}."""
        # Arrange
        {self._generate_arrange_section(test_data)}
        
        # Act
        result = {function_spec.name}({params})
        
        # Assert
        {self._generate_assert_section(function_spec, test_data)}'''
    
    def _create_error_test_function(self, test_name: str, function_spec: FunctionSpec,
                                  test_data: Dict[str, Any], description: str) -> str:
        """Create an error test function string."""
        params = ', '.join([f"{k}={repr(v)}" for k, v in test_data.items()])
        
        return f'''    def {test_name}(self):
        """{description}."""
        # Arrange
        {self._generate_arrange_section(test_data)}
        
        # Act & Assert
        with self.assertRaises((ValueError, TypeError, Exception)):
            {function_spec.name}({params})'''
    
    def _create_init_test(self, class_spec: ClassSpec) -> Optional[str]:
        """Create initialization test for a class."""
        init_method = next((m for m in class_spec.methods if m.name == '__init__'), None)
        if not init_method:
            return None
        
        test_data = self._generate_normal_test_data(init_method.parameters[1:])  # Skip 'self'
        params = ', '.join([f"{k}={repr(v)}" for k, v in test_data.items()])
        
        return f'''    def test_{class_spec.name.lower()}_initialization(self):
        """Test class initialization."""
        # Arrange & Act
        instance = {class_spec.name}({params})
        
        # Assert
        self.assertIsInstance(instance, {class_spec.name})'''
    
    def _generate_normal_test_data(self, parameters: List[Parameter]) -> Dict[str, Any]:
        """Generate normal test data for parameters."""
        test_data = {}
        for param in parameters:
            if param.name == 'self':
                continue
            test_data[param.name] = self._get_sample_value(param)
        return test_data
    
    def _generate_edge_test_data(self, parameters: List[Parameter]) -> Dict[str, Any]:
        """Generate edge case test data for parameters."""
        test_data = {}
        for param in parameters:
            if param.name == 'self':
                continue
            test_data[param.name] = self._get_edge_value(param)
        return test_data
    
    def _generate_error_test_data(self, parameters: List[Parameter]) -> Dict[str, Any]:
        """Generate error case test data for parameters."""
        test_data = {}
        for param in parameters:
            if param.name == 'self':
                continue
            test_data[param.name] = self._get_invalid_value(param)
        return test_data
    
    def _get_sample_value(self, param: Parameter) -> Any:
        """Get a sample value for a parameter."""
        if param.default_value is not None:
            return param.default_value
        
        if param.param_type:
            type_name = getattr(param.param_type, '__name__', str(param.param_type))
            if type_name in ['str', 'string']:
                return "test_string"
            elif type_name in ['int', 'integer']:
                return 42
            elif type_name in ['float']:
                return 3.14
            elif type_name in ['bool', 'boolean']:
                return True
            elif type_name in ['list']:
                return [1, 2, 3]
            elif type_name in ['dict']:
                return {"key": "value"}
        
        return "test_value"
    
    def _get_edge_value(self, param: Parameter) -> Any:
        """Get an edge case value for a parameter."""
        if param.param_type:
            type_name = getattr(param.param_type, '__name__', str(param.param_type))
            if type_name in ['str', 'string']:
                return ""
            elif type_name in ['int', 'integer']:
                return 0
            elif type_name in ['float']:
                return 0.0
            elif type_name in ['bool', 'boolean']:
                return False
            elif type_name in ['list']:
                return []
            elif type_name in ['dict']:
                return {}
        
        return None
    
    def _get_invalid_value(self, param: Parameter) -> Any:
        """Get an invalid value for a parameter."""
        if param.param_type:
            type_name = getattr(param.param_type, '__name__', str(param.param_type))
            if type_name in ['str', 'string']:
                return 123  # Invalid type
            elif type_name in ['int', 'integer']:
                return "not_a_number"  # Invalid type
            elif type_name in ['float']:
                return "not_a_float"  # Invalid type
            elif type_name in ['bool', 'boolean']:
                return "not_a_bool"  # Invalid type
            elif type_name in ['list']:
                return "not_a_list"  # Invalid type
            elif type_name in ['dict']:
                return "not_a_dict"  # Invalid type
        
        return object()  # Generic invalid value
    
    def _generate_test_imports(self, code: str, spec: Union[FunctionSpec, ClassSpec, ModuleSpec]) -> str:
        """Generate import statements for tests."""
        imports = ["import unittest"]
        
        # Extract imports from the original code
        try:
            tree = ast.parse(code)
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    for alias in node.names:
                        imports.append(f"import {alias.name}")
                elif isinstance(node, ast.ImportFrom):
                    if node.module:
                        items = [alias.name for alias in node.names]
                        imports.append(f"from {node.module} import {', '.join(items)}")
        except:
            pass  # If parsing fails, continue with basic imports
        
        # Add import for the code being tested
        if isinstance(spec, (FunctionSpec, ClassSpec)):
            imports.append(f"from your_module import {spec.name}")
        elif isinstance(spec, ModuleSpec):
            imports.append(f"import {spec.name}")
        
        return '\n'.join(imports)
    
    def _generate_arrange_section(self, test_data: Dict[str, Any]) -> str:
        """Generate the arrange section of a test."""
        if not test_data:
            return "pass"
        
        lines = []
        for key, value in test_data.items():
            lines.append(f"        {key} = {repr(value)}")
        
        return '\n'.join(lines) if lines else "pass"
    
    def _generate_assert_section(self, function_spec: FunctionSpec, test_data: Dict[str, Any]) -> str:
        """Generate the assert section of a test."""
        if function_spec.return_type:
            # Use the new assertion generation method
            return self.generate_assertion_for_outcome(function_spec.return_type, "result")
        else:
            return "self.assertIsNotNone(result)"
    
    def _get_function_test_template(self) -> str:
        """Get the template for function tests."""
        return '''{imports}


class {test_class_name}(unittest.TestCase):
    """Test cases for {function_name} function."""

{test_methods}


if __name__ == '__main__':
    unittest.main()'''
    
    def _get_class_test_template(self) -> str:
        """Get the template for class tests."""
        return '''{imports}


class {test_class_name}(unittest.TestCase):
    """Test cases for {class_name} class."""

{test_methods}


if __name__ == '__main__':
    unittest.main()'''
    
    def _get_module_test_template(self) -> str:
        """Get the template for module tests."""
        return '''{imports}


class Test{module_name_title}(unittest.TestCase):
    """Test cases for {module_name} module."""

{test_methods}


if __name__ == '__main__':
    unittest.main()'''
    
    def generate_mock_data(self, data_type: type) -> Any:
        """
        Generate mock data for testing.
        
        Args:
            data_type: The type of data to generate
            
        Returns:
            Any: Generated mock data
        """
        try:
            return self._generate_mock_data_by_type(data_type)
        except Exception as e:
            raise TestGenerationError(
                f"Failed to generate mock data for type {data_type}: {str(e)}",
                test_type="mock_data"
            )
    
    def generate_edge_case_scenarios(self, function_spec: FunctionSpec) -> List[Dict[str, Any]]:
        """
        Generate edge case test scenarios for a function.
        
        Args:
            function_spec: The function specification
            
        Returns:
            List[Dict[str, Any]]: List of edge case scenarios
        """
        scenarios = []
        
        try:
            # Empty/None scenarios
            empty_scenario = {}
            for param in function_spec.parameters:
                if param.name != 'self':
                    empty_scenario[param.name] = self._get_empty_value(param)
            if empty_scenario:
                scenarios.append({
                    'name': 'empty_values',
                    'data': empty_scenario,
                    'description': 'Test with empty/None values'
                })
            
            # Boundary value scenarios
            boundary_scenario = {}
            for param in function_spec.parameters:
                if param.name != 'self':
                    boundary_value = self._get_boundary_value(param)
                    if boundary_value is not None:
                        boundary_scenario[param.name] = boundary_value
            if boundary_scenario:
                scenarios.append({
                    'name': 'boundary_values',
                    'data': boundary_scenario,
                    'description': 'Test with boundary values'
                })
            
            # Large data scenarios
            large_data_scenario = {}
            for param in function_spec.parameters:
                if param.name != 'self':
                    large_value = self._get_large_value(param)
                    if large_value is not None:
                        large_data_scenario[param.name] = large_value
            if large_data_scenario:
                scenarios.append({
                    'name': 'large_data',
                    'data': large_data_scenario,
                    'description': 'Test with large data sets'
                })
            
            return scenarios
            
        except Exception as e:
            raise TestGenerationError(
                f"Failed to generate edge case scenarios for function '{function_spec.name}': {str(e)}",
                test_type="edge_cases"
            )
    
    def generate_assertion_for_outcome(self, expected_outcome: Any, result_variable: str = "result") -> str:
        """
        Generate appropriate assertion for expected outcome.
        
        Args:
            expected_outcome: The expected outcome value
            result_variable: Name of the result variable
            
        Returns:
            str: Generated assertion statement
        """
        if expected_outcome is None:
            return f"self.assertIsNone({result_variable})"
        elif isinstance(expected_outcome, bool):
            return f"self.assertEqual({result_variable}, {expected_outcome})"
        elif isinstance(expected_outcome, (int, float, str)):
            return f"self.assertEqual({result_variable}, {repr(expected_outcome)})"
        elif isinstance(expected_outcome, (list, tuple)):
            return f"self.assertEqual({result_variable}, {repr(expected_outcome)})"
        elif isinstance(expected_outcome, dict):
            return f"self.assertEqual({result_variable}, {repr(expected_outcome)})"
        elif isinstance(expected_outcome, type):
            return f"self.assertIsInstance({result_variable}, {expected_outcome.__name__})"
        else:
            return f"self.assertEqual({result_variable}, {repr(expected_outcome)})"
    
    def _generate_mock_data_by_type(self, data_type: type) -> Any:
        """Generate mock data based on the specific type."""
        if data_type is None or data_type == type(None):
            return None
        
        type_name = getattr(data_type, '__name__', str(data_type))
        
        # Handle basic types
        if type_name in ['str', 'string'] or data_type == str:
            return "mock_string"
        elif type_name in ['int', 'integer'] or data_type == int:
            return 42
        elif type_name in ['float'] or data_type == float:
            return 3.14
        elif type_name in ['bool', 'boolean'] or data_type == bool:
            return True
        elif type_name in ['list'] or data_type == list:
            return ["item1", "item2", "item3"]
        elif type_name in ['dict'] or data_type == dict:
            return {"key1": "value1", "key2": "value2"}
        elif type_name in ['tuple'] or data_type == tuple:
            return ("item1", "item2")
        elif type_name in ['set'] or data_type == set:
            return {"item1", "item2", "item3"}
        
        # Handle typing module types
        if hasattr(data_type, '__origin__'):
            origin = data_type.__origin__
            if origin == list:
                return ["mock_item1", "mock_item2"]
            elif origin == dict:
                return {"mock_key": "mock_value"}
            elif origin == tuple:
                return ("mock_item1", "mock_item2")
            elif origin == set:
                return {"mock_item1", "mock_item2"}
        
        # Handle complex types
        if hasattr(data_type, '__module__') and data_type.__module__ == 'datetime':
            if type_name == 'datetime':
                from datetime import datetime
                return datetime(2023, 1, 1, 12, 0, 0)
            elif type_name == 'date':
                from datetime import date
                return date(2023, 1, 1)
            elif type_name == 'time':
                from datetime import time
                return time(12, 0, 0)
        
        # Default fallback
        return f"mock_{type_name.lower()}"
    
    def _get_empty_value(self, param: Parameter) -> Any:
        """Get empty/None value for a parameter."""
        if param.param_type:
            type_name = getattr(param.param_type, '__name__', str(param.param_type))
            if type_name in ['str', 'string']:
                return ""
            elif type_name in ['int', 'integer']:
                return 0
            elif type_name in ['float']:
                return 0.0
            elif type_name in ['bool', 'boolean']:
                return False
            elif type_name in ['list']:
                return []
            elif type_name in ['dict']:
                return {}
            elif type_name in ['tuple']:
                return ()
            elif type_name in ['set']:
                return set()
        
        return None
    
    def _get_boundary_value(self, param: Parameter) -> Any:
        """Get boundary value for a parameter."""
        if param.param_type:
            type_name = getattr(param.param_type, '__name__', str(param.param_type))
            if type_name in ['int', 'integer']:
                return -1  # Common boundary value
            elif type_name in ['float']:
                return -0.1
            elif type_name in ['str', 'string']:
                return "a"  # Single character
            elif type_name in ['list']:
                return [None]  # Single None item
            elif type_name in ['dict']:
                return {"": ""}  # Empty key-value
        
        return None
    
    def _get_large_value(self, param: Parameter) -> Any:
        """Get large value for a parameter."""
        if param.param_type:
            type_name = getattr(param.param_type, '__name__', str(param.param_type))
            if type_name in ['int', 'integer']:
                return 999999
            elif type_name in ['float']:
                return 999999.999
            elif type_name in ['str', 'string']:
                return "x" * 1000  # Long string
            elif type_name in ['list']:
                return list(range(100))  # Large list
            elif type_name in ['dict']:
                return {f"key{i}": f"value{i}" for i in range(50)}  # Large dict
        
        return None