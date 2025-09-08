"""
Unit tests for the error handling generator.

This module tests the comprehensive error handling system including
parameter validation, exception handling patterns, and custom validation
function generation.
"""

import unittest
from unittest.mock import Mock, patch
from typing import List, Dict, Any

from python_code_agent.generator.error_handler import (
    ErrorHandlingGenerator, ParameterValidator, ErrorType, ValidationLevel,
    ErrorHandlingSpec, ValidationRule, ErrorHandlingPattern
)
from python_code_agent.models import Parameter
from python_code_agent.exceptions import CodeGenerationError


class TestParameterValidator(unittest.TestCase):
    """Test cases for the ParameterValidator class."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.validator = ParameterValidator()
    
    def test_generate_parameter_validation_empty_parameters(self):
        """Test parameter validation with empty parameter list."""
        result = self.validator.generate_parameter_validation([])
        self.assertEqual(result, "")
    
    def test_generate_parameter_validation_basic_level(self):
        """Test parameter validation with basic validation level."""
        params = [
            Parameter(name="name", param_type=str, required=True),
            Parameter(name="age", param_type=int, required=False, default_value=0)
        ]
        
        result = self.validator.generate_parameter_validation(params, ValidationLevel.BASIC)
        
        self.assertIn("Parameter validation", result)
        self.assertIn("name", result)
        self.assertIn("is None", result)
        self.assertIn("ValueError", result)
    
    def test_generate_parameter_validation_strict_level(self):
        """Test parameter validation with strict validation level."""
        params = [
            Parameter(name="data", param_type=dict, required=True),
            Parameter(name="count", param_type=int, required=True)
        ]
        
        result = self.validator.generate_parameter_validation(params, ValidationLevel.STRICT)
        
        self.assertIn("isinstance", result)
        self.assertIn("TypeError", result)
        self.assertIn("data", result)
        self.assertIn("count", result)
    
    def test_generate_parameter_validation_comprehensive_level(self):
        """Test parameter validation with comprehensive validation level."""
        params = [
            Parameter(name="value", param_type=float, required=True),
            Parameter(name="items", param_type=list, required=True)
        ]
        
        result = self.validator.generate_parameter_validation(params, ValidationLevel.COMPREHENSIVE)
        
        self.assertIn("isinstance", result)
        self.assertIn("math.isnan", result)
        self.assertIn("math.isinf", result)
        self.assertIn("TypeError", result)
        self.assertIn("ValueError", result)
    
    def test_generate_int_validation_with_constraints(self):
        """Test integer validation with min/max constraints."""
        param = Parameter(name="score", param_type=int, required=True)
        param.min_value = 0
        param.max_value = 100
        
        result = self.validator._generate_int_validation(param, ValidationLevel.COMPREHENSIVE)
        
        self.assertIn("score < 0", result[0])
        self.assertIn("score > 100", result[2])
        self.assertIn("ValueError", result[1])
        self.assertIn("ValueError", result[3])
    
    def test_generate_string_validation_with_length_constraints(self):
        """Test string validation with length constraints."""
        param = Parameter(name="username", param_type=str, required=True)
        param.min_length = 3
        param.max_length = 20
        param.allow_empty = False
        
        result = self.validator._generate_string_validation(param, ValidationLevel.STRICT)
        
        result_str = "\n".join(result)
        self.assertIn("strip()", result_str)
        self.assertIn("len(username) < 3", result_str)
        self.assertIn("len(username) > 20", result_str)
        self.assertIn("cannot be empty", result_str)
    
    def test_generate_list_validation_with_constraints(self):
        """Test list validation with length constraints."""
        param = Parameter(name="items", param_type=list, required=True)
        param.min_length = 1
        param.max_length = 10
        param.allow_empty = False
        
        result = self.validator._generate_list_validation(param, ValidationLevel.COMPREHENSIVE)
        
        result_str = "\n".join(result)
        self.assertIn("not items", result_str)
        self.assertIn("len(items) < 1", result_str)
        self.assertIn("len(items) > 10", result_str)
    
    def test_generate_dict_validation_with_required_keys(self):
        """Test dictionary validation with required keys."""
        param = Parameter(name="config", param_type=dict, required=True)
        param.required_keys = ["host", "port", "database"]
        param.allow_empty = False
        
        result = self.validator._generate_dict_validation(param, ValidationLevel.STRICT)
        
        result_str = "\n".join(result)
        self.assertIn("not config", result_str)
        self.assertIn("'host' not in config", result_str)
        self.assertIn("'port' not in config", result_str)
        self.assertIn("'database' not in config", result_str)
        self.assertIn("KeyError", result_str)


class TestErrorHandlingGenerator(unittest.TestCase):
    """Test cases for the ErrorHandlingGenerator class."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.generator = ErrorHandlingGenerator()
    
    def test_initialization(self):
        """Test proper initialization of ErrorHandlingGenerator."""
        self.assertIsInstance(self.generator.parameter_validator, ParameterValidator)
        self.assertIsInstance(self.generator.common_patterns, dict)
        self.assertIn(ErrorType.FILE_NOT_FOUND, self.generator.common_patterns)
        self.assertIn(ErrorType.KEY_ERROR, self.generator.common_patterns)
    
    def test_generate_error_handling_basic(self):
        """Test basic error handling generation."""
        params = [Parameter(name="filename", param_type=str, required=True)]
        spec = ErrorHandlingSpec(
            function_name="read_file",
            parameters=params,
            validation_level=ValidationLevel.BASIC
        )
        
        result = self.generator.generate_error_handling(spec)
        
        self.assertIn("Parameter validation", result)
        self.assertIn("filename", result)
        self.assertIn("try:", result)
        self.assertIn("except", result)
    
    def test_generate_error_handling_with_logging(self):
        """Test error handling generation with logging enabled."""
        params = [Parameter(name="data", param_type=dict, required=True)]
        spec = ErrorHandlingSpec(
            function_name="process_data",
            parameters=params,
            generate_logging=True
        )
        
        result = self.generator.generate_error_handling(spec)
        
        self.assertIn("import logging", result)
        self.assertIn("logger = logging.getLogger", result)
        self.assertIn("logger.debug", result)
        self.assertIn("logger.error", result)
    
    def test_generate_error_handling_with_custom_exceptions(self):
        """Test error handling generation with custom exceptions."""
        params = [Parameter(name="value", param_type=int, required=True)]
        spec = ErrorHandlingSpec(
            function_name="calculate",
            parameters=params,
            custom_exceptions=["CalculationError", "InvalidInputError"]
        )
        
        result = self.generator.generate_error_handling(spec)
        
        self.assertIn("except CalculationError", result)
        self.assertIn("except InvalidInputError", result)
    
    def test_generate_error_handling_with_return_error_info(self):
        """Test error handling generation with error info return."""
        params = [Parameter(name="input_data", param_type=str, required=True)]
        spec = ErrorHandlingSpec(
            function_name="parse_input",
            parameters=params,
            return_error_info=True
        )
        
        result = self.generator.generate_error_handling(spec)
        
        self.assertIn('"success": False', result)
        self.assertIn('"error":', result)
        self.assertIn('"error_type":', result)
    
    def test_get_relevant_patterns_file_operations(self):
        """Test getting relevant patterns for file operations."""
        params = [
            Parameter(name="filename", param_type=str, required=True),
            Parameter(name="mode", param_type=str, required=False, default_value="r")
        ]
        spec = ErrorHandlingSpec(function_name="read_file", parameters=params)
        
        patterns = self.generator._get_relevant_patterns(spec)
        
        pattern_types = [p.error_types[0] for p in patterns]
        self.assertIn(ErrorType.FILE_NOT_FOUND, pattern_types)
        self.assertIn(ErrorType.PERMISSION_ERROR, pattern_types)
    
    def test_get_relevant_patterns_dict_operations(self):
        """Test getting relevant patterns for dictionary operations."""
        params = [Parameter(name="data", param_type=dict, required=True)]
        spec = ErrorHandlingSpec(function_name="process_dict", parameters=params)
        
        patterns = self.generator._get_relevant_patterns(spec)
        
        pattern_types = [p.error_types[0] for p in patterns]
        self.assertIn(ErrorType.KEY_ERROR, pattern_types)
    
    def test_get_relevant_patterns_list_operations(self):
        """Test getting relevant patterns for list operations."""
        params = [Parameter(name="items", param_type=list, required=True)]
        spec = ErrorHandlingSpec(function_name="process_list", parameters=params)
        
        patterns = self.generator._get_relevant_patterns(spec)
        
        pattern_types = [p.error_types[0] for p in patterns]
        self.assertIn(ErrorType.INDEX_ERROR, pattern_types)
    
    def test_generate_exception_handling_patterns(self):
        """Test generation of specific exception handling patterns."""
        error_types = [ErrorType.FILE_NOT_FOUND, ErrorType.PERMISSION_ERROR]
        
        result = self.generator.generate_exception_handling_patterns(error_types)
        
        self.assertIn("try:", result)
        self.assertIn("except FileNotFoundError", result)
        self.assertIn("except PermissionError", result)
        self.assertIn("Required file not found", result)
        self.assertIn("Permission denied", result)
    
    def test_generate_exception_handling_patterns_empty(self):
        """Test generation with empty error types list."""
        result = self.generator.generate_exception_handling_patterns([])
        self.assertEqual(result, "")
    
    def test_create_validation_function(self):
        """Test creation of standalone validation function."""
        params = [
            Parameter(name="name", param_type=str, required=True),
            Parameter(name="age", param_type=int, required=True)
        ]
        
        result = self.generator.create_validation_function(
            "user_registration", params, ValidationLevel.STRICT
        )
        
        self.assertIn("def _validate_user_registration_parameters", result)
        self.assertIn("name, age", result)
        self.assertIn('"""Validate parameters for user_registration function."""', result)
        self.assertIn("isinstance", result)
    
    def test_create_validation_function_no_params(self):
        """Test creation of validation function with no parameters."""
        result = self.generator.create_validation_function("simple_func", [])
        
        self.assertIn("def _validate_simple_func_parameters", result)
        self.assertIn("pass  # No validation required", result)
    
    def test_generate_custom_exception_handling(self):
        """Test generation of custom exception handling."""
        custom_exceptions = ["CustomError", "BusinessLogicError"]
        
        result = self.generator._generate_custom_exception_handling(custom_exceptions)
        
        self.assertIn("except CustomError", result)
        self.assertIn("except BusinessLogicError", result)
        self.assertIn("Custom error in function", result)
    
    def test_generate_logging_code(self):
        """Test generation of logging code."""
        result = self.generator._generate_logging_code("test_function")
        
        self.assertIn("import logging", result)
        self.assertIn("logger = logging.getLogger(__name__)", result)
        self.assertIn("Entering function: test_function", result)
        self.assertIn("Successfully completed function: test_function", result)
        self.assertIn("Error in function test_function", result)
        self.assertIn("exc_info=True", result)


class TestErrorHandlingPatterns(unittest.TestCase):
    """Test cases for error handling patterns and specifications."""
    
    def test_error_handling_pattern_creation(self):
        """Test creation of error handling patterns."""
        pattern = ErrorHandlingPattern(
            error_types=(ErrorType.VALUE_ERROR,),
            handler_code="except ValueError: pass",
            description="Handle value errors",
            priority=2
        )
        
        self.assertEqual(pattern.error_types, (ErrorType.VALUE_ERROR,))
        self.assertEqual(pattern.handler_code, "except ValueError: pass")
        self.assertEqual(pattern.description, "Handle value errors")
        self.assertEqual(pattern.priority, 2)
    
    def test_error_handling_spec_creation(self):
        """Test creation of error handling specifications."""
        params = [Parameter(name="value", param_type=int, required=True)]
        spec = ErrorHandlingSpec(
            function_name="test_func",
            parameters=params,
            validation_level=ValidationLevel.COMPREHENSIVE,
            custom_exceptions=["CustomError"],
            handle_common_errors=True,
            generate_logging=True,
            return_error_info=False
        )
        
        self.assertEqual(spec.function_name, "test_func")
        self.assertEqual(spec.parameters, params)
        self.assertEqual(spec.validation_level, ValidationLevel.COMPREHENSIVE)
        self.assertEqual(spec.custom_exceptions, ["CustomError"])
        self.assertTrue(spec.handle_common_errors)
        self.assertTrue(spec.generate_logging)
        self.assertFalse(spec.return_error_info)
    
    def test_validation_rule_creation(self):
        """Test creation of validation rules."""
        rule = ValidationRule(
            parameter_name="email",
            validation_type="email_format",
            validation_code="if '@' not in email: raise ValueError('Invalid email')",
            error_message="Email must contain @ symbol",
            is_required=True
        )
        
        self.assertEqual(rule.parameter_name, "email")
        self.assertEqual(rule.validation_type, "email_format")
        self.assertIn("@", rule.validation_code)
        self.assertEqual(rule.error_message, "Email must contain @ symbol")
        self.assertTrue(rule.is_required)


class TestErrorHandlingIntegration(unittest.TestCase):
    """Integration tests for the complete error handling system."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.generator = ErrorHandlingGenerator()
    
    def test_complete_error_handling_generation(self):
        """Test complete error handling generation for a complex function."""
        params = [
            Parameter(name="filename", param_type=str, required=True),
            Parameter(name="data", param_type=dict, required=True),
            Parameter(name="options", param_type=list, required=False, default_value=[])
        ]
        
        spec = ErrorHandlingSpec(
            function_name="save_data_to_file",
            parameters=params,
            validation_level=ValidationLevel.COMPREHENSIVE,
            custom_exceptions=["DataValidationError", "FileWriteError"],
            handle_common_errors=True,
            generate_logging=True,
            return_error_info=False
        )
        
        result = self.generator.generate_error_handling(spec)
        
        # Check parameter validation
        self.assertIn("Parameter validation", result)
        self.assertIn("filename is None", result)
        self.assertIn("data is None", result)
        
        # Check type validation
        self.assertIn("isinstance", result)
        
        # Check try-catch blocks
        self.assertIn("try:", result)
        self.assertIn("except FileNotFoundError", result)
        self.assertIn("except PermissionError", result)
        self.assertIn("except KeyError", result)
        
        # Check custom exceptions
        self.assertIn("except DataValidationError", result)
        self.assertIn("except FileWriteError", result)
        
        # Check logging
        self.assertIn("import logging", result)
        self.assertIn("logger.debug", result)
        self.assertIn("logger.error", result)
    
    def test_validation_function_integration(self):
        """Test integration of validation function creation."""
        params = [
            Parameter(name="username", param_type=str, required=True),
            Parameter(name="password", param_type=str, required=True),
            Parameter(name="age", param_type=int, required=True)
        ]
        
        # Add constraints to parameters
        params[0].min_length = 3
        params[0].max_length = 20
        params[0].allow_empty = False
        
        params[1].min_length = 8
        params[1].allow_empty = False
        
        params[2].min_value = 13
        params[2].max_value = 120
        
        result = self.generator.create_validation_function(
            "create_user", params, ValidationLevel.COMPREHENSIVE
        )
        
        # Check function signature
        self.assertIn("def _validate_create_user_parameters(username, password, age):", result)
        
        # Check parameter validation
        self.assertIn("username is None", result)
        self.assertIn("password is None", result)
        self.assertIn("age is None", result)
        
        # Check type validation
        self.assertIn("isinstance(username, str)", result)
        self.assertIn("isinstance(password, str)", result)
        self.assertIn("isinstance(age, int)", result)
        
        # Check constraint validation
        self.assertIn("len(username) < 3", result)
        self.assertIn("len(username) > 20", result)
        self.assertIn("len(password) < 8", result)
        self.assertIn("age < 13", result)
        self.assertIn("age > 120", result)


class TestAdvancedErrorHandling(unittest.TestCase):
    """Test cases for advanced error handling features."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.generator = ErrorHandlingGenerator()
    
    def test_generate_edge_case_handling(self):
        """Test generation of edge case handling code."""
        from python_code_agent.models import FunctionSpec
        
        params = [
            Parameter(name="email", param_type=str, required=True),
            Parameter(name="count", param_type=int, required=True),
            Parameter(name="data", param_type=list, required=True)
        ]
        
        function_spec = FunctionSpec(
            name="process_user_data",
            parameters=params
        )
        
        result = self.generator.generate_edge_case_handling(function_spec)
        
        self.assertIn("email format", result)
        self.assertIn("non-negative", result)
        self.assertIn("empty collection", result)
        self.assertIn("None values", result)
    
    def test_generate_robust_error_handling(self):
        """Test generation of robust error handling with all features."""
        from python_code_agent.models import FunctionSpec
        
        params = [
            Parameter(name="filename", param_type=str, required=True),
            Parameter(name="timeout", param_type=float, required=False, default_value=30.0)
        ]
        
        function_spec = FunctionSpec(
            name="download_file",
            parameters=params
        )
        
        result = self.generator.generate_robust_error_handling(
            function_spec,
            validation_level=ValidationLevel.COMPREHENSIVE,
            include_logging=True,
            include_retry_logic=True
        )
        
        self.assertIn("import logging", result)
        self.assertIn("import time", result)
        self.assertIn("max_retries", result)
        self.assertIn("exponential backoff", result)
        self.assertIn("Parameter validation", result)
        self.assertIn("ConnectionError", result)
        self.assertIn("TimeoutError", result)
    
    def test_identify_parameter_edge_cases_email(self):
        """Test identification of email parameter edge cases."""
        param = Parameter(name="user_email", param_type=str, required=True)
        
        edge_cases = self.generator._identify_parameter_edge_cases(param, [])
        
        edge_case_code = "\n".join(["\n".join(case) for case in edge_cases])
        self.assertIn("email format", edge_case_code)
        self.assertIn("valid email address", edge_case_code)
        self.assertIn("@", edge_case_code)
    
    def test_identify_parameter_edge_cases_url(self):
        """Test identification of URL parameter edge cases."""
        param = Parameter(name="api_url", param_type=str, required=True)
        
        edge_cases = self.generator._identify_parameter_edge_cases(param, [])
        
        edge_case_code = "\n".join(["\n".join(case) for case in edge_cases])
        self.assertIn("URL format", edge_case_code)
        self.assertIn("valid URL", edge_case_code)
        self.assertIn("https?://", edge_case_code)
    
    def test_identify_parameter_edge_cases_count(self):
        """Test identification of count parameter edge cases."""
        param = Parameter(name="item_count", param_type=int, required=True)
        
        edge_cases = self.generator._identify_parameter_edge_cases(param, [])
        
        edge_case_code = "\n".join(["\n".join(case) for case in edge_cases])
        self.assertIn("non-negative", edge_case_code)
        self.assertIn("< 0", edge_case_code)
    
    def test_identify_function_edge_cases_file_operations(self):
        """Test identification of file operation edge cases."""
        from python_code_agent.models import FunctionSpec
        
        function_spec = FunctionSpec(name="read_file_content")
        
        edge_cases = self.generator._identify_function_edge_cases(function_spec, [])
        
        edge_case_code = "\n".join(edge_cases)
        self.assertIn("file operation edge cases", edge_case_code)
        self.assertIn("permissions", edge_case_code)
    
    def test_identify_function_edge_cases_math_operations(self):
        """Test identification of mathematical operation edge cases."""
        from python_code_agent.models import FunctionSpec
        
        function_spec = FunctionSpec(name="calculate_average")
        
        edge_cases = self.generator._identify_function_edge_cases(function_spec, [])
        
        edge_case_code = "\n".join(edge_cases)
        self.assertIn("mathematical operation edge cases", edge_case_code)
        self.assertIn("division by zero", edge_case_code)
    
    def test_additional_error_types(self):
        """Test that additional error types are properly initialized."""
        self.assertIn(ErrorType.ZERO_DIVISION_ERROR, self.generator.common_patterns)
        self.assertIn(ErrorType.OVERFLOW_ERROR, self.generator.common_patterns)
        self.assertIn(ErrorType.MEMORY_ERROR, self.generator.common_patterns)
        self.assertIn(ErrorType.TIMEOUT_ERROR, self.generator.common_patterns)
        self.assertIn(ErrorType.CONNECTION_ERROR, self.generator.common_patterns)
    
    def test_enhanced_float_validation(self):
        """Test enhanced float validation with range checking."""
        param = Parameter(name="temperature", param_type=float, required=True)
        param.min_value = -273.15  # Absolute zero
        param.max_value = 1000.0
        
        result = self.generator.parameter_validator._generate_float_validation(
            param, ValidationLevel.COMPREHENSIVE
        )
        
        result_str = "\n".join(result)
        self.assertIn("math.isnan", result_str)
        self.assertIn("math.isinf", result_str)
        self.assertIn("temperature < -273.15", result_str)
        self.assertIn("temperature > 1000.0", result_str)


class TestInputValidationGeneration(unittest.TestCase):
    """Test cases for input validation generation functionality."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.generator = ErrorHandlingGenerator()
    
    def test_generate_boundary_condition_validation(self):
        """Test generation of boundary condition validation."""
        from python_code_agent.generator.error_handler import BoundaryCondition
        
        conditions = [
            BoundaryCondition(
                parameter_name="age",
                condition_type="min",
                value=0,
                inclusive=True,
                error_message="Age must be non-negative"
            ),
            BoundaryCondition(
                parameter_name="score",
                condition_type="range",
                value=[0, 100],
                inclusive=True,
                error_message="Score must be between 0 and 100"
            )
        ]
        
        result = self.generator.generate_boundary_condition_validation(conditions)
        
        self.assertIn("Boundary condition validation", result)
        self.assertIn("age >= 0", result)
        self.assertIn("0 >= score <= 100", result)
        self.assertIn("Age must be non-negative", result)
        self.assertIn("Score must be between 0 and 100", result)
    
    def test_generate_custom_validation_function(self):
        """Test generation of custom validation functions."""
        from python_code_agent.generator.error_handler import CustomValidator
        
        validator = CustomValidator(
            name="validate_positive_number",
            function_code="return value > 0",
            parameters=["value"],
            return_type="bool",
            error_message="Value must be positive"
        )
        
        result = self.generator.generate_custom_validation_function(validator)
        
        self.assertIn("def validate_positive_number(value) -> bool:", result)
        self.assertIn("return value > 0", result)
        self.assertIn("Value must be positive", result)
    
    def test_generate_type_checking_validation(self):
        """Test generation of type checking validation."""
        params = [
            Parameter(name="name", param_type=str, required=True),
            Parameter(name="count", param_type=int, required=True),
            Parameter(name="data", param_type=list, required=True)
        ]
        
        result = self.generator.generate_type_checking_validation(params, strict_mode=True)
        
        self.assertIn("Type checking validation", result)
        self.assertIn("isinstance(name, str)", result)
        self.assertIn("isinstance(count, int)", result)
        self.assertIn("isinstance(data, list)", result)
        self.assertIn("TypeError", result)
    
    def test_generate_input_sanitization(self):
        """Test generation of input sanitization code."""
        params = [
            Parameter(name="user_input", param_type=str, required=True),
            Parameter(name="sql_query", param_type=str, required=True),
            Parameter(name="count", param_type=int, required=True),
            Parameter(name="items", param_type=list, required=True)
        ]
        
        result = self.generator.generate_input_sanitization(params)
        
        self.assertIn("Input sanitization", result)
        self.assertIn("strip()", result)
        self.assertIn("SQL injection prevention", result)
        self.assertIn("dangerous_patterns", result)
        self.assertIn("Remove duplicates", result)
    
    def test_generate_validation_patterns(self):
        """Test generation of common validation patterns."""
        patterns = self.generator.generate_validation_patterns()
        
        self.assertIn('email', patterns)
        self.assertIn('url', patterns)
        self.assertIn('phone', patterns)
        self.assertIn('password', patterns)
        
        # Check email pattern
        email_pattern = patterns['email']
        self.assertIn("validate_email", email_pattern)
        self.assertIn("re.match", email_pattern)
        
        # Check password pattern
        password_pattern = patterns['password']
        self.assertIn("validate_password_strength", password_pattern)
        self.assertIn("[A-Z]", password_pattern)
        self.assertIn("[a-z]", password_pattern)
    
    def test_generate_input_validation_suite(self):
        """Test generation of comprehensive input validation suite."""
        from python_code_agent.models import FunctionSpec
        from python_code_agent.generator.error_handler import ValidationRule, BoundaryCondition, CustomValidator
        
        params = [
            Parameter(name="username", param_type=str, required=True),
            Parameter(name="age", param_type=int, required=True)
        ]
        
        function_spec = FunctionSpec(name="create_user", parameters=params)
        
        validation_rules = [
            ValidationRule(
                parameter_name="username",
                validation_type="length_check",
                validation_code="if len(username) < 3: raise ValueError('Username too short')",
                error_message="Username must be at least 3 characters"
            )
        ]
        
        boundary_conditions = [
            BoundaryCondition(
                parameter_name="age",
                condition_type="min",
                value=18,
                inclusive=True,
                error_message="Must be 18 or older"
            )
        ]
        
        custom_validators = [
            CustomValidator(
                name="validate_username_format",
                function_code="return username.isalnum()",
                parameters=["username"],
                return_type="bool",
                error_message="Username must be alphanumeric"
            )
        ]
        
        result = self.generator.generate_input_validation_suite(
            function_spec, validation_rules, boundary_conditions, custom_validators
        )
        
        self.assertIn("def validate_username_format", result)
        self.assertIn("def validate_create_user_input", result)
        self.assertIn("Type checking validation", result)
        self.assertIn("Boundary condition validation", result)
        self.assertIn("Custom validation rule", result)
        self.assertIn("Apply custom validator", result)
    
    def test_generate_comprehensive_input_validation(self):
        """Test generation of comprehensive input validation."""
        from python_code_agent.models import FunctionSpec
        
        params = [
            Parameter(name="email", param_type=str, required=True),
            Parameter(name="password", param_type=str, required=True),
            Parameter(name="age", param_type=int, required=True)
        ]
        
        function_spec = FunctionSpec(name="register_user", parameters=params)
        
        result = self.generator.generate_comprehensive_input_validation(
            function_spec, include_sanitization=True, include_patterns=True
        )
        
        self.assertIn("def validate_email", result)
        self.assertIn("def validate_password_strength", result)
        self.assertIn("def comprehensive_validate_register_user", result)
        self.assertIn("Input sanitization", result)
        self.assertIn("Type checking validation", result)
        self.assertIn("Email validation", result)
        self.assertIn("Password strength validation", result)


if __name__ == '__main__':
    unittest.main()