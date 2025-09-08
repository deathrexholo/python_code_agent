"""
Error handling generator for Python code.

This module provides functionality to generate comprehensive error handling
logic for Python functions, classes, and modules, including parameter validation,
exception handling patterns, and custom validation functions.
"""

from typing import List, Dict, Any, Optional, Set, Type
from dataclasses import dataclass
from enum import Enum

from ..models import Parameter, FunctionSpec, ValidationResult
from ..exceptions import CodeGenerationError


class ErrorType(Enum):
    """Types of errors that can be handled."""
    TYPE_ERROR = "type_error"
    VALUE_ERROR = "value_error"
    ATTRIBUTE_ERROR = "attribute_error"
    KEY_ERROR = "key_error"
    INDEX_ERROR = "index_error"
    FILE_NOT_FOUND = "file_not_found"
    PERMISSION_ERROR = "permission_error"
    NETWORK_ERROR = "network_error"
    CUSTOM_ERROR = "custom_error"
    ZERO_DIVISION_ERROR = "zero_division_error"
    OVERFLOW_ERROR = "overflow_error"
    MEMORY_ERROR = "memory_error"
    TIMEOUT_ERROR = "timeout_error"
    CONNECTION_ERROR = "connection_error"


class ValidationLevel(Enum):
    """Levels of validation strictness."""
    BASIC = "basic"
    STRICT = "strict"
    COMPREHENSIVE = "comprehensive"


@dataclass(frozen=True)
class ErrorHandlingPattern:
    """Represents an error handling pattern."""
    error_types: tuple  # Changed from List to tuple for hashability
    handler_code: str
    description: str
    priority: int = 1


@dataclass
class ValidationRule:
    """Represents a parameter validation rule."""
    parameter_name: str
    validation_type: str
    validation_code: str
    error_message: str
    is_required: bool = True
    priority: int = 1
    applies_to_types: List[Type] = None


@dataclass
class BoundaryCondition:
    """Represents a boundary condition for validation."""
    parameter_name: str
    condition_type: str  # 'min', 'max', 'range', 'length', 'pattern', 'custom'
    value: Any
    inclusive: bool = True
    error_message: str = ""


@dataclass
class CustomValidator:
    """Represents a custom validation function."""
    name: str
    function_code: str
    parameters: List[str]
    return_type: str = "bool"
    error_message: str = ""


@dataclass
class ErrorHandlingSpec:
    """Specification for error handling generation."""
    function_name: str
    parameters: List[Parameter]
    validation_level: ValidationLevel = ValidationLevel.BASIC
    custom_exceptions: List[str] = None
    handle_common_errors: bool = True
    generate_logging: bool = False
    return_error_info: bool = False


class ParameterValidator:
    """Generates parameter validation code."""
    
    def __init__(self):
        """Initialize the parameter validator."""
        self.type_validators = {
            int: self._generate_int_validation,
            float: self._generate_float_validation,
            str: self._generate_string_validation,
            bool: self._generate_bool_validation,
            list: self._generate_list_validation,
            dict: self._generate_dict_validation,
        }
    
    def generate_parameter_validation(self, parameters: List[Parameter], 
                                    validation_level: ValidationLevel = ValidationLevel.BASIC) -> str:
        """
        Generate parameter validation code for a function.
        
        Args:
            parameters: List of function parameters to validate
            validation_level: Level of validation strictness
            
        Returns:
            String containing parameter validation code
        """
        if not parameters:
            return ""
        
        validation_lines = []
        validation_lines.append("    # Parameter validation")
        
        for param in parameters:
            if param.required or validation_level != ValidationLevel.BASIC:
                validation_code = self._generate_param_validation(param, validation_level)
                if validation_code:
                    validation_lines.extend(validation_code)
        
        return "\n".join(validation_lines) if validation_lines else ""
    
    def _generate_param_validation(self, param: Parameter, 
                                 validation_level: ValidationLevel) -> List[str]:
        """Generate validation code for a single parameter."""
        lines = []
        param_name = param.name
        param_type = param.type
        
        # Required parameter check
        if param.required and not param.default_value:
            lines.append(f"    if {param_name} is None:")
            lines.append(f"        raise ValueError(f\"Parameter '{param_name}' is required\")")
        
        # Type validation
        if param_type and validation_level in [ValidationLevel.STRICT, ValidationLevel.COMPREHENSIVE]:
            type_check = self._get_type_check_code(param_name, param_type)
            if type_check:
                lines.extend(type_check)
        
        # Custom validation based on type
        if param_type in self.type_validators:
            custom_validation = self.type_validators[param_type](param, validation_level)
            if custom_validation:
                lines.extend(custom_validation)
        
        return lines
    
    def _get_type_check_code(self, param_name: str, param_type: type) -> List[str]:
        """Generate type checking code for a parameter."""
        if param_type == Any:
            return []
        
        type_name = getattr(param_type, '__name__', str(param_type))
        return [
            f"    if not isinstance({param_name}, {type_name}):",
            f"        raise TypeError(f\"Parameter '{param_name}' must be of type {type_name}, got \" + f\"{{type({param_name}).__name__}}\")"
        ]
    
    def _generate_int_validation(self, param: Parameter, validation_level: ValidationLevel) -> List[str]:
        """Generate validation code for integer parameters."""
        lines = []
        param_name = param.name
        
        if validation_level == ValidationLevel.COMPREHENSIVE:
            # Add range validation if specified in constraints
            if hasattr(param, 'min_value') and param.min_value is not None:
                lines.append(f"    if {param_name} < {param.min_value}:")
                lines.append(f"        raise ValueError(f\"Parameter '{param_name}' must be >= {param.min_value}, got \" + f\"{{{param_name}}}\")")
            
            if hasattr(param, 'max_value') and param.max_value is not None:
                lines.append(f"    if {param_name} > {param.max_value}:")
                lines.append(f"        raise ValueError(f\"Parameter '{param_name}' must be <= {param.max_value}, got \" + f\"{{{param_name}}}\")")
        
        return lines
    
    def _generate_float_validation(self, param: Parameter, validation_level: ValidationLevel) -> List[str]:
        """Generate validation code for float parameters."""
        lines = []
        param_name = param.name
        
        if validation_level == ValidationLevel.COMPREHENSIVE:
            lines.append(f"    if not isinstance({param_name}, (int, float)):")
            lines.append(f"        raise TypeError(f\"Parameter '{param_name}' must be numeric, got {{type({param_name}).__name__}}\")")
            
            # Check for NaN and infinity
            lines.append(f"    import math")
            lines.append(f"    if math.isnan({param_name}) or math.isinf({param_name}):")
            lines.append(f"        raise ValueError(f\"Parameter '{param_name}' cannot be NaN or infinity\")")
            
            # Range validation
            if hasattr(param, 'min_value') and param.min_value is not None:
                lines.append(f"    if {param_name} < {param.min_value}:")
                lines.append(f"        raise ValueError(f\"Parameter '{param_name}' must be >= {param.min_value}, got \" + f\"{{{param_name}}}\")")
            
            if hasattr(param, 'max_value') and param.max_value is not None:
                lines.append(f"    if {param_name} > {param.max_value}:")
                lines.append(f"        raise ValueError(f\"Parameter '{param_name}' must be <= {param.max_value}, got \" + f\"{{{param_name}}}\")")
        
        return lines
    
    def _generate_string_validation(self, param: Parameter, validation_level: ValidationLevel) -> List[str]:
        """Generate validation code for string parameters."""
        lines = []
        param_name = param.name
        
        if validation_level in [ValidationLevel.STRICT, ValidationLevel.COMPREHENSIVE]:
            # Check for empty strings if not allowed
            if hasattr(param, 'allow_empty') and not param.allow_empty:
                lines.append(f"    if not {param_name}.strip():")
                lines.append(f"        raise ValueError(f\"Parameter '{param_name}' cannot be empty\")")
            
            # Length validation
            if hasattr(param, 'min_length') and param.min_length is not None:
                lines.append(f"    if len({param_name}) < {param.min_length}:")
                lines.append(f"        raise ValueError(f\"Parameter '{param_name}' must be at least {param.min_length} characters long\")")
            
            if hasattr(param, 'max_length') and param.max_length is not None:
                lines.append(f"    if len({param_name}) > {param.max_length}:")
                lines.append(f"        raise ValueError(f\"Parameter '{param_name}' must be at most {param.max_length} characters long\")")
        
        return lines
    
    def _generate_bool_validation(self, param: Parameter, validation_level: ValidationLevel) -> List[str]:
        """Generate validation code for boolean parameters."""
        # Boolean validation is typically just type checking
        return []
    
    def _generate_list_validation(self, param: Parameter, validation_level: ValidationLevel) -> List[str]:
        """Generate validation code for list parameters."""
        lines = []
        param_name = param.name
        
        if validation_level in [ValidationLevel.STRICT, ValidationLevel.COMPREHENSIVE]:
            # Check for empty lists if not allowed
            if hasattr(param, 'allow_empty') and not param.allow_empty:
                lines.append(f"    if not {param_name}:")
                lines.append(f"        raise ValueError(f\"Parameter '{param_name}' cannot be empty\")")
            
            # Length validation
            if hasattr(param, 'min_length') and param.min_length is not None:
                lines.append(f"    if len({param_name}) < {param.min_length}:")
                lines.append(f"        raise ValueError(f\"Parameter '{param_name}' must have at least {param.min_length} items\")")
            
            if hasattr(param, 'max_length') and param.max_length is not None:
                lines.append(f"    if len({param_name}) > {param.max_length}:")
                lines.append(f"        raise ValueError(f\"Parameter '{param_name}' must have at most {param.max_length} items\")")
        
        return lines
    
    def _generate_dict_validation(self, param: Parameter, validation_level: ValidationLevel) -> List[str]:
        """Generate validation code for dictionary parameters."""
        lines = []
        param_name = param.name
        
        if validation_level in [ValidationLevel.STRICT, ValidationLevel.COMPREHENSIVE]:
            # Check for empty dictionaries if not allowed
            if hasattr(param, 'allow_empty') and not param.allow_empty:
                lines.append(f"    if not {param_name}:")
                lines.append(f"        raise ValueError(f\"Parameter '{param_name}' cannot be empty\")")
            
            # Required keys validation
            if hasattr(param, 'required_keys') and param.required_keys:
                for key in param.required_keys:
                    lines.append(f"    if '{key}' not in {param_name}:")
                    lines.append(f"        raise KeyError(f\"Parameter '{param_name}' must contain key '{key}'\")")
        
        return lines


class ErrorHandlingGenerator:
    """Generates comprehensive error handling code for Python functions."""
    
    def __init__(self):
        """Initialize the error handling generator."""
        self.parameter_validator = ParameterValidator()
        self.common_patterns = self._initialize_common_patterns()
    
    def generate_error_handling(self, spec: ErrorHandlingSpec) -> str:
        """
        Generate comprehensive error handling code for a function.
        
        Args:
            spec: Error handling specification
            
        Returns:
            String containing error handling code
        """
        code_lines = []
        
        # Generate parameter validation
        param_validation = self.parameter_validator.generate_parameter_validation(
            spec.parameters, spec.validation_level
        )
        if param_validation:
            code_lines.append(param_validation)
        
        # Generate try-catch blocks for common errors
        if spec.handle_common_errors:
            try_catch_code = self._generate_try_catch_patterns(spec)
            if try_catch_code:
                code_lines.append(try_catch_code)
        
        # Generate custom exception handling
        if spec.custom_exceptions:
            custom_handling = self._generate_custom_exception_handling(spec.custom_exceptions)
            if custom_handling:
                code_lines.append(custom_handling)
        
        # Generate logging if requested
        if spec.generate_logging:
            logging_code = self._generate_logging_code(spec.function_name)
            if logging_code:
                code_lines.append(logging_code)
        
        return "\n\n".join(code_lines) if code_lines else ""
    
    def _initialize_common_patterns(self) -> Dict[ErrorType, ErrorHandlingPattern]:
        """Initialize common error handling patterns."""
        patterns = {}
        
        patterns[ErrorType.FILE_NOT_FOUND] = ErrorHandlingPattern(
            error_types=(ErrorType.FILE_NOT_FOUND,),
            handler_code="""    except FileNotFoundError as e:
        raise FileNotFoundError(f"Required file not found: {e.filename}") from e""",
            description="Handle file not found errors",
            priority=1
        )
        
        patterns[ErrorType.PERMISSION_ERROR] = ErrorHandlingPattern(
            error_types=(ErrorType.PERMISSION_ERROR,),
            handler_code="""    except PermissionError as e:
        raise PermissionError(f"Permission denied: {e}") from e""",
            description="Handle permission errors",
            priority=1
        )
        
        patterns[ErrorType.KEY_ERROR] = ErrorHandlingPattern(
            error_types=(ErrorType.KEY_ERROR,),
            handler_code="""    except KeyError as e:
        raise KeyError(f"Required key not found: {e}") from e""",
            description="Handle dictionary key errors",
            priority=2
        )
        
        patterns[ErrorType.INDEX_ERROR] = ErrorHandlingPattern(
            error_types=(ErrorType.INDEX_ERROR,),
            handler_code="""    except IndexError as e:
        raise IndexError(f"Index out of range: {e}") from e""",
            description="Handle list/tuple index errors",
            priority=2
        )
        
        patterns[ErrorType.TYPE_ERROR] = ErrorHandlingPattern(
            error_types=(ErrorType.TYPE_ERROR,),
            handler_code="""    except TypeError as e:
        raise TypeError(f"Type error in operation: {e}") from e""",
            description="Handle type errors",
            priority=3
        )
        
        patterns[ErrorType.VALUE_ERROR] = ErrorHandlingPattern(
            error_types=(ErrorType.VALUE_ERROR,),
            handler_code="""    except ValueError as e:
        raise ValueError(f"Invalid value: {e}") from e""",
            description="Handle value errors",
            priority=3
        )
        
        patterns[ErrorType.ZERO_DIVISION_ERROR] = ErrorHandlingPattern(
            error_types=(ErrorType.ZERO_DIVISION_ERROR,),
            handler_code="""    except ZeroDivisionError as e:
        raise ValueError(f"Division by zero error: {e}") from e""",
            description="Handle division by zero errors",
            priority=2
        )
        
        patterns[ErrorType.OVERFLOW_ERROR] = ErrorHandlingPattern(
            error_types=(ErrorType.OVERFLOW_ERROR,),
            handler_code="""    except OverflowError as e:
        raise ValueError(f"Numeric overflow error: {e}") from e""",
            description="Handle numeric overflow errors",
            priority=2
        )
        
        patterns[ErrorType.MEMORY_ERROR] = ErrorHandlingPattern(
            error_types=(ErrorType.MEMORY_ERROR,),
            handler_code="""    except MemoryError as e:
        raise RuntimeError(f"Insufficient memory: {e}") from e""",
            description="Handle memory errors",
            priority=1
        )
        
        patterns[ErrorType.TIMEOUT_ERROR] = ErrorHandlingPattern(
            error_types=(ErrorType.TIMEOUT_ERROR,),
            handler_code="""    except TimeoutError as e:
        raise TimeoutError(f"Operation timed out: {e}") from e""",
            description="Handle timeout errors",
            priority=2
        )
        
        patterns[ErrorType.CONNECTION_ERROR] = ErrorHandlingPattern(
            error_types=(ErrorType.CONNECTION_ERROR,),
            handler_code="""    except ConnectionError as e:
        raise ConnectionError(f"Connection failed: {e}") from e""",
            description="Handle connection errors",
            priority=2
        )
        
        return patterns
    
    def _generate_try_catch_patterns(self, spec: ErrorHandlingSpec) -> str:
        """Generate try-catch blocks for common error patterns."""
        lines = []
        lines.append("    try:")
        lines.append("        # Main function logic goes here")
        lines.append("        pass  # Replace with actual implementation")
        
        # Add exception handlers based on function context
        relevant_patterns = self._get_relevant_patterns(spec)
        for pattern in sorted(relevant_patterns, key=lambda p: p.priority):
            lines.append(pattern.handler_code)
        
        # Add generic exception handler
        if spec.return_error_info:
            lines.append("""    except Exception as e:
        return {"success": False, "error": str(e), "error_type": type(e).__name__}""")
        else:
            lines.append(f"""    except Exception as e:
        raise RuntimeError(f"Unexpected error in {spec.function_name}: {{e}}") from e""")
        
        return "\n".join(lines)
    
    def _get_relevant_patterns(self, spec: ErrorHandlingSpec) -> List[ErrorHandlingPattern]:
        """Get error handling patterns relevant to the function specification."""
        relevant = []
        
        # Analyze function parameters and context to determine relevant patterns
        for param in spec.parameters:
            if param.param_type == str and 'file' in param.name.lower():
                relevant.append(self.common_patterns[ErrorType.FILE_NOT_FOUND])
                relevant.append(self.common_patterns[ErrorType.PERMISSION_ERROR])
            elif param.param_type == dict:
                relevant.append(self.common_patterns[ErrorType.KEY_ERROR])
            elif param.param_type == list:
                relevant.append(self.common_patterns[ErrorType.INDEX_ERROR])
        
        # Always include basic error types for comprehensive handling
        if spec.validation_level == ValidationLevel.COMPREHENSIVE:
            relevant.extend([
                self.common_patterns[ErrorType.TYPE_ERROR],
                self.common_patterns[ErrorType.VALUE_ERROR]
            ])
        
        return list(set(relevant))  # Remove duplicates
    
    def _generate_custom_exception_handling(self, custom_exceptions: List[str]) -> str:
        """Generate handling for custom exceptions."""
        lines = []
        
        for exception_name in custom_exceptions:
            lines.append(f"    except {exception_name} as e:")
            lines.append(f"        # Handle {exception_name}")
            lines.append(f"        raise {exception_name}(f\"Custom error in function: {{e}}\") from e")
        
        return "\n".join(lines) if lines else ""
    
    def generate_boundary_condition_validation(self, conditions: List[BoundaryCondition]) -> str:
        """
        Generate validation code for boundary conditions.
        
        Args:
            conditions: List of boundary conditions to validate
            
        Returns:
            String containing boundary condition validation code
        """
        if not conditions:
            return ""
        
        lines = []
        lines.append("    # Boundary condition validation")
        
        for condition in conditions:
            param_name = condition.parameter_name
            condition_type = condition.condition_type
            value = condition.value
            inclusive = condition.inclusive
            error_msg = condition.error_message or f"Boundary condition failed for {param_name}"
            
            if condition_type == "min":
                operator = ">=" if inclusive else ">"
                lines.append(f"    if not ({param_name} {operator} {value}):")
                lines.append(f"        raise ValueError(f\"{error_msg}: {{param_name}} must be {operator} {value}\")")
            
            elif condition_type == "max":
                operator = "<=" if inclusive else "<"
                lines.append(f"    if not ({param_name} {operator} {value}):")
                lines.append(f"        raise ValueError(f\"{error_msg}: {{param_name}} must be {operator} {value}\")")
            
            elif condition_type == "range":
                min_val, max_val = value if isinstance(value, (list, tuple)) else (0, value)
                min_op = ">=" if inclusive else ">"
                max_op = "<=" if inclusive else "<"
                lines.append(f"    if not ({min_val} {min_op} {param_name} {max_op} {max_val}):")
                lines.append(f"        raise ValueError(f\"{error_msg}: {{param_name}} must be between {min_val} and {max_val}\")")
            
            elif condition_type == "length":
                if isinstance(value, (list, tuple)):
                    min_len, max_len = value
                    lines.append(f"    if not ({min_len} <= len({param_name}) <= {max_len}):")
                    lines.append(f"        raise ValueError(f\"{error_msg}: {{param_name}} length must be between {min_len} and {max_len}\")")
                else:
                    lines.append(f"    if len({param_name}) != {value}:")
                    lines.append(f"        raise ValueError(f\"{error_msg}: {{param_name}} length must be {value}\")")
            
            elif condition_type == "pattern":
                lines.append(f"    import re")
                lines.append(f"    if not re.match(r'{value}', {param_name}):")
                lines.append(f"        raise ValueError(f\"{error_msg}: {{param_name}} must match pattern '{value}'\")")
            
            elif condition_type == "custom":
                lines.append(f"    if not ({value}):")
                lines.append(f"        raise ValueError(f\"{error_msg}\")")
        
        return "\n".join(lines)
    
    def generate_custom_validation_function(self, validator: CustomValidator) -> str:
        """
        Generate a custom validation function.
        
        Args:
            validator: Custom validator specification
            
        Returns:
            String containing custom validation function code
        """
        lines = []
        
        # Function signature
        params_str = ", ".join(validator.parameters)
        lines.append(f"def {validator.name}({params_str}) -> {validator.return_type}:")
        
        # Docstring
        lines.append(f'    """Custom validation function for {validator.name}."""')
        
        # Function body
        function_lines = validator.function_code.split('\n')
        for line in function_lines:
            lines.append(f"    {line}" if line.strip() else "")
        
        # Error handling if validation fails
        if validator.error_message:
            lines.append(f"    # Validation failed")
            lines.append(f"    raise ValueError(f\"{validator.error_message}\")")
        
        return "\n".join(lines)
    
    def generate_type_checking_validation(self, parameters: List[Parameter], 
                                        strict_mode: bool = True) -> str:
        """
        Generate comprehensive type checking validation code.
        
        Args:
            parameters: List of parameters to validate
            strict_mode: Whether to use strict type checking
            
        Returns:
            String containing type checking validation code
        """
        if not parameters:
            return ""
        
        lines = []
        lines.append("    # Type checking validation")
        
        for param in parameters:
            param_name = param.name
            param_type = param.param_type
            
            if param_type == Any:
                continue
            
            # Basic type checking
            if hasattr(param_type, '__name__'):
                type_name = param_type.__name__
            else:
                type_name = str(param_type)
            
            lines.append(f"    if not isinstance({param_name}, {type_name}):")
            lines.append(f"        raise TypeError(f\"Parameter '{param_name}' must be of type {type_name}, \"")
            lines.append(f"                       f\"got {{type({param_name}).__name__}}\")")
            
            # Additional type-specific validation
            if strict_mode:
                if param_type == str:
                    lines.append(f"    if isinstance({param_name}, str) and not {param_name}:")
                    lines.append(f"        raise ValueError(f\"String parameter '{param_name}' cannot be empty\")")
                
                elif param_type in [list, tuple]:
                    lines.append(f"    if hasattr({param_name}, '__len__') and len({param_name}) == 0:")
                    lines.append(f"        # Empty collection - consider if this is valid for your use case")
                    lines.append(f"        pass  # Add specific handling if needed")
                
                elif param_type == dict:
                    lines.append(f"    if isinstance({param_name}, dict) and not {param_name}:")
                    lines.append(f"        # Empty dictionary - consider if this is valid for your use case")
                    lines.append(f"        pass  # Add specific handling if needed")
                
                elif param_type in [int, float]:
                    lines.append(f"    if isinstance({param_name}, (int, float)):")
                    lines.append(f"        import math")
                    lines.append(f"        if math.isnan({param_name}) or math.isinf({param_name}):")
                    lines.append(f"            raise ValueError(f\"Numeric parameter '{param_name}' cannot be NaN or infinity\")")
        
        return "\n".join(lines)
    
    def generate_input_validation_suite(self, function_spec: FunctionSpec,
                                      validation_rules: List[ValidationRule] = None,
                                      boundary_conditions: List[BoundaryCondition] = None,
                                      custom_validators: List[CustomValidator] = None) -> str:
        """
        Generate a comprehensive input validation suite.
        
        Args:
            function_spec: Function specification
            validation_rules: Custom validation rules
            boundary_conditions: Boundary conditions to check
            custom_validators: Custom validation functions
            
        Returns:
            String containing comprehensive input validation code
        """
        lines = []
        validation_rules = validation_rules or []
        boundary_conditions = boundary_conditions or []
        custom_validators = custom_validators or []
        
        # Generate custom validation functions first
        for validator in custom_validators:
            custom_func = self.generate_custom_validation_function(validator)
            lines.append(custom_func)
            lines.append("")
        
        # Main validation function
        func_name = f"validate_{function_spec.name}_input"
        param_names = [p.name for p in function_spec.parameters]
        
        lines.append(f"def {func_name}({', '.join(param_names)}):")
        lines.append(f'    """Comprehensive input validation for {function_spec.name}."""')
        
        # Type checking
        type_validation = self.generate_type_checking_validation(function_spec.parameters)
        if type_validation:
            lines.append(type_validation)
            lines.append("")
        
        # Parameter validation
        param_validation = self.parameter_validator.generate_parameter_validation(
            function_spec.parameters, ValidationLevel.COMPREHENSIVE
        )
        if param_validation:
            lines.append(param_validation)
            lines.append("")
        
        # Boundary condition validation
        boundary_validation = self.generate_boundary_condition_validation(boundary_conditions)
        if boundary_validation:
            lines.append(boundary_validation)
            lines.append("")
        
        # Custom validation rules
        for rule in validation_rules:
            lines.append(f"    # Custom validation rule: {rule.validation_type}")
            lines.append(f"    {rule.validation_code}")
            lines.append("")
        
        # Call custom validators
        for validator in custom_validators:
            validator_params = [p for p in param_names if p in validator.parameters]
            if validator_params:
                lines.append(f"    # Apply custom validator: {validator.name}")
                lines.append(f"    if not {validator.name}({', '.join(validator_params)}):")
                lines.append(f"        raise ValueError(f\"{validator.error_message or 'Custom validation failed'}\")")
                lines.append("")
        
        lines.append("    # All validations passed")
        lines.append("    return True")
        
        return "\n".join(lines)
    
    def generate_input_sanitization(self, parameters: List[Parameter]) -> str:
        """
        Generate input sanitization code for parameters.
        
        Args:
            parameters: List of parameters to sanitize
            
        Returns:
            String containing input sanitization code
        """
        if not parameters:
            return ""
        
        lines = []
        lines.append("    # Input sanitization")
        
        for param in parameters:
            param_name = param.name
            param_type = param.param_type
            
            if param_type == str:
                # String sanitization
                lines.append(f"    # Sanitize string parameter: {param_name}")
                lines.append(f"    if isinstance({param_name}, str):")
                lines.append(f"        {param_name} = {param_name}.strip()  # Remove leading/trailing whitespace")
                
                # Check for common injection patterns
                if 'sql' in param_name.lower() or 'query' in param_name.lower():
                    lines.append(f"        # Basic SQL injection prevention")
                    lines.append(f"        dangerous_patterns = [';', '--', '/*', '*/', 'xp_', 'sp_']")
                    lines.append(f"        for pattern in dangerous_patterns:")
                    lines.append(f"            if pattern in {param_name}.lower():")
                    lines.append(f"                raise ValueError(f\"Potentially dangerous pattern detected in {param_name}: {{pattern}}\")")
                
                if 'script' in param_name.lower() or 'html' in param_name.lower():
                    lines.append(f"        # Basic XSS prevention")
                    lines.append(f"        import html")
                    lines.append(f"        {param_name} = html.escape({param_name})")
            
            elif param_type in [int, float]:
                # Numeric sanitization
                lines.append(f"    # Sanitize numeric parameter: {param_name}")
                lines.append(f"    if isinstance({param_name}, str):")
                lines.append(f"        try:")
                lines.append(f"            {param_name} = {param_type.__name__}({param_name})")
                lines.append(f"        except ValueError:")
                lines.append(f"            raise ValueError(f\"Cannot convert '{param_name}' to {param_type.__name__}\")")
            
            elif param_type == list:
                # List sanitization
                lines.append(f"    # Sanitize list parameter: {param_name}")
                lines.append(f"    if isinstance({param_name}, list):")
                lines.append(f"        {param_name} = [item for item in {param_name} if item is not None]")
                lines.append(f"        # Remove duplicates while preserving order")
                lines.append(f"        seen = set()")
                lines.append(f"        {param_name} = [x for x in {param_name} if not (x in seen or seen.add(x))]")
            
            elif param_type == dict:
                # Dictionary sanitization
                lines.append(f"    # Sanitize dictionary parameter: {param_name}")
                lines.append(f"    if isinstance({param_name}, dict):")
                lines.append(f"        # Remove None values")
                lines.append(f"        {param_name} = {{k: v for k, v in {param_name}.items() if v is not None}}")
                lines.append(f"        # Ensure all keys are strings")
                lines.append(f"        {param_name} = {{str(k): v for k, v in {param_name}.items()}}")
        
        return "\n".join(lines)
    
    def generate_validation_patterns(self) -> Dict[str, str]:
        """
        Generate common validation patterns for reuse.
        
        Returns:
            Dictionary of validation pattern names to code
        """
        patterns = {}
        
        # Email validation pattern
        patterns['email'] = '''
def validate_email(email: str) -> bool:
    """Validate email address format."""
    import re
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None
'''
        
        # URL validation pattern
        patterns['url'] = '''
def validate_url(url: str) -> bool:
    """Validate URL format."""
    import re
    pattern = r'^https?://[^\\s/$.?#].[^\\s]*$'
    return re.match(pattern, url) is not None
'''
        
        # Phone number validation pattern
        patterns['phone'] = '''
def validate_phone(phone: str) -> bool:
    """Validate phone number format."""
    import re
    # Remove all non-digit characters
    digits_only = re.sub(r'\\D', '', phone)
    # Check if it's a valid length (10-15 digits)
    return 10 <= len(digits_only) <= 15
'''
        
        # Credit card validation pattern
        patterns['credit_card'] = '''
def validate_credit_card(card_number: str) -> bool:
    """Validate credit card number using Luhn algorithm."""
    # Remove spaces and hyphens
    card_number = card_number.replace(' ', '').replace('-', '')
    
    # Check if all characters are digits
    if not card_number.isdigit():
        return False
    
    # Luhn algorithm
    def luhn_check(card_num):
        def digits_of(n):
            return [int(d) for d in str(n)]
        
        digits = digits_of(card_num)
        odd_digits = digits[-1::-2]
        even_digits = digits[-2::-2]
        checksum = sum(odd_digits)
        for d in even_digits:
            checksum += sum(digits_of(d*2))
        return checksum % 10 == 0
    
    return luhn_check(card_number)
'''
        
        # Password strength validation
        patterns['password'] = '''
def validate_password_strength(password: str, min_length: int = 8) -> bool:
    """Validate password strength."""
    import re
    
    if len(password) < min_length:
        return False
    
    # Check for at least one uppercase letter
    if not re.search(r'[A-Z]', password):
        return False
    
    # Check for at least one lowercase letter
    if not re.search(r'[a-z]', password):
        return False
    
    # Check for at least one digit
    if not re.search(r'\\d', password):
        return False
    
    # Check for at least one special character
    if not re.search(r'[!@#$%^&*(),.?":{}|<>]', password):
        return False
    
    return True
'''
        
        # Date validation pattern
        patterns['date'] = '''
def validate_date(date_str: str, format_str: str = "%Y-%m-%d") -> bool:
    """Validate date string format."""
    from datetime import datetime
    try:
        datetime.strptime(date_str, format_str)
        return True
    except ValueError:
        return False
'''
        
        # IP address validation
        patterns['ip_address'] = '''
def validate_ip_address(ip: str) -> bool:
    """Validate IP address format."""
    import re
    
    # IPv4 pattern
    ipv4_pattern = r'^(?:(?:25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)\\.){3}(?:25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)$'
    
    # IPv6 pattern (simplified)
    ipv6_pattern = r'^(?:[0-9a-fA-F]{1,4}:){7}[0-9a-fA-F]{1,4}$'
    
    return re.match(ipv4_pattern, ip) is not None or re.match(ipv6_pattern, ip) is not None
'''
        
        return patterns
    
    def generate_comprehensive_input_validation(self, function_spec: FunctionSpec,
                                              include_sanitization: bool = True,
                                              include_patterns: bool = True,
                                              validation_level: ValidationLevel = ValidationLevel.COMPREHENSIVE) -> str:
        """
        Generate the most comprehensive input validation possible.
        
        Args:
            function_spec: Function specification
            include_sanitization: Whether to include input sanitization
            include_patterns: Whether to include common validation patterns
            validation_level: Level of validation strictness
            
        Returns:
            String containing comprehensive input validation code
        """
        lines = []
        
        # Add common validation patterns if requested
        if include_patterns:
            patterns = self.generate_validation_patterns()
            for pattern_name, pattern_code in patterns.items():
                lines.append(pattern_code.strip())
                lines.append("")
        
        # Main validation function
        func_name = f"comprehensive_validate_{function_spec.name}"
        param_names = [p.name for p in function_spec.parameters]
        
        lines.append(f"def {func_name}({', '.join(param_names)}):")
        lines.append(f'    """Comprehensive input validation and sanitization for {function_spec.name}."""')
        
        # Input sanitization
        if include_sanitization:
            sanitization = self.generate_input_sanitization(function_spec.parameters)
            if sanitization:
                lines.append(sanitization)
                lines.append("")
        
        # Type checking
        type_validation = self.generate_type_checking_validation(function_spec.parameters, strict_mode=True)
        if type_validation:
            lines.append(type_validation)
            lines.append("")
        
        # Parameter validation
        param_validation = self.parameter_validator.generate_parameter_validation(
            function_spec.parameters, validation_level
        )
        if param_validation:
            lines.append(param_validation)
            lines.append("")
        
        # Apply pattern-based validation for recognized parameter types
        for param in function_spec.parameters:
            param_name = param.name.lower()
            
            if 'email' in param_name and include_patterns:
                lines.append(f"    # Email validation")
                lines.append(f"    if not validate_email({param.name}):")
                lines.append(f"        raise ValueError(f\"Invalid email format: {{{param.name}}}\")")
                lines.append("")
            
            elif 'url' in param_name and include_patterns:
                lines.append(f"    # URL validation")
                lines.append(f"    if not validate_url({param.name}):")
                lines.append(f"        raise ValueError(f\"Invalid URL format: {{{param.name}}}\")")
                lines.append("")
            
            elif 'phone' in param_name and include_patterns:
                lines.append(f"    # Phone number validation")
                lines.append(f"    if not validate_phone({param.name}):")
                lines.append(f"        raise ValueError(f\"Invalid phone number format: {{{param.name}}}\")")
                lines.append("")
            
            elif 'password' in param_name and include_patterns:
                lines.append(f"    # Password strength validation")
                lines.append(f"    if not validate_password_strength({param.name}):")
                lines.append(f"        raise ValueError(f\"Password does not meet strength requirements\")")
                lines.append("")
            
            elif 'date' in param_name and include_patterns:
                lines.append(f"    # Date format validation")
                lines.append(f"    if not validate_date({param.name}):")
                lines.append(f"        raise ValueError(f\"Invalid date format: {{{param.name}}}\")")
                lines.append("")
            
            elif 'ip' in param_name and include_patterns:
                lines.append(f"    # IP address validation")
                lines.append(f"    if not validate_ip_address({param.name}):")
                lines.append(f"        raise ValueError(f\"Invalid IP address format: {{{param.name}}}\")")
                lines.append("")
        
        lines.append("    # All validations passed successfully")
        lines.append("    return True")
        
        return "\n".join(lines)
    
    def _generate_logging_code(self, function_name: str) -> str:
        """Generate logging code for error handling."""
        return f"""    import logging
    logger = logging.getLogger(__name__)
    
    try:
        logger.debug(f"Entering function: {function_name}")
        # Function implementation here
        logger.debug(f"Successfully completed function: {function_name}")
    except Exception as e:
        logger.error(f"Error in function {function_name}: {{e}}", exc_info=True)
        raise"""
    
    def generate_exception_handling_patterns(self, error_types: List[ErrorType]) -> str:
        """
        Generate exception handling patterns for specific error types.
        
        Args:
            error_types: List of error types to handle
            
        Returns:
            String containing exception handling code
        """
        if not error_types:
            return ""
        
        patterns = []
        for error_type in error_types:
            if error_type in self.common_patterns:
                patterns.append(self.common_patterns[error_type])
        
        # Sort by priority and generate code
        patterns.sort(key=lambda p: p.priority)
        
        code_lines = ["    try:", "        # Implementation code here", "        pass"]
        for pattern in patterns:
            code_lines.append(pattern.handler_code)
        
        return "\n".join(code_lines)
    
    def create_validation_function(self, function_name: str, parameters: List[Parameter],
                                 validation_level: ValidationLevel = ValidationLevel.BASIC) -> str:
        """
        Create a standalone validation function for parameters.
        
        Args:
            function_name: Name of the function being validated
            parameters: List of parameters to validate
            validation_level: Level of validation strictness
            
        Returns:
            String containing validation function code
        """
        validation_func_name = f"_validate_{function_name}_parameters"
        
        lines = []
        lines.append(f"def {validation_func_name}({', '.join(p.name for p in parameters)}):")
        lines.append(f'    """Validate parameters for {function_name} function."""')
        
        # Generate parameter validation
        param_validation = self.parameter_validator.generate_parameter_validation(
            parameters, validation_level
        )
        if param_validation:
            lines.append(param_validation)
        else:
            lines.append("    pass  # No validation required")
        
        return "\n".join(lines)
    
    def generate_edge_case_handling(self, function_spec: FunctionSpec, 
                                  context_hints: List[str] = None) -> str:
        """
        Generate edge case handling code based on function specification.
        
        Args:
            function_spec: Specification of the function
            context_hints: Additional context hints for edge case detection
            
        Returns:
            String containing edge case handling code
        """
        lines = []
        context_hints = context_hints or []
        
        # Analyze function parameters for potential edge cases
        for param in function_spec.parameters:
            edge_cases = self._identify_parameter_edge_cases(param, context_hints)
            for edge_case in edge_cases:
                lines.extend(edge_case)
        
        # Add function-specific edge cases based on name and context
        function_edge_cases = self._identify_function_edge_cases(function_spec, context_hints)
        lines.extend(function_edge_cases)
        
        return "\n".join(lines) if lines else ""
    
    def _identify_parameter_edge_cases(self, param: Parameter, context_hints: List[str]) -> List[List[str]]:
        """Identify edge cases for a specific parameter."""
        edge_cases = []
        param_name = param.name
        
        # String parameter edge cases
        if param.param_type == str:
            edge_cases.append([
                f"    # Handle empty string edge case for {param_name}",
                f"    if isinstance({param_name}, str) and not {param_name}.strip():",
                f"        raise ValueError(f\"Parameter '{param_name}' cannot be empty or whitespace only\")"
            ])
            
            # Special string patterns
            if 'email' in param_name.lower():
                edge_cases.append([
                    f"    # Validate email format for {param_name}",
                    f"    import re",
                    f"    if not re.match(r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\\.[a-zA-Z]{{2,}}$', {param_name}):",
                    f"        raise ValueError(f\"Parameter '{param_name}' must be a valid email address\")"
                ])
            
            if 'url' in param_name.lower() or 'uri' in param_name.lower():
                edge_cases.append([
                    f"    # Validate URL format for {param_name}",
                    f"    import re",
                    f"    if not re.match(r'^https?://[^\\s/$.?#].[^\\s]*$', {param_name}):",
                    f"        raise ValueError(f\"Parameter '{param_name}' must be a valid URL\")"
                ])
        
        # Numeric parameter edge cases
        elif param.param_type in [int, float]:
            edge_cases.append([
                f"    # Handle zero value edge case for {param_name}",
                f"    if {param_name} == 0 and 'zero' not in '{param_name}'.lower():",
                f"        # Consider if zero is a valid value for this parameter",
                f"        pass  # Add specific zero handling if needed"
            ])
            
            if 'count' in param_name.lower() or 'size' in param_name.lower() or 'length' in param_name.lower():
                edge_cases.append([
                    f"    # Ensure {param_name} is non-negative",
                    f"    if {param_name} < 0:",
                    f"        raise ValueError(f\"Parameter '{param_name}' must be non-negative, got {{{param_name}}}\")"
                ])
        
        # Collection parameter edge cases
        elif param.param_type in [list, tuple, set]:
            edge_cases.append([
                f"    # Handle empty collection edge case for {param_name}",
                f"    if len({param_name}) == 0:",
                f"        # Consider if empty collection is valid",
                f"        pass  # Add specific empty collection handling if needed"
            ])
            
            edge_cases.append([
                f"    # Check for None values in collection {param_name}",
                f"    if any(item is None for item in {param_name}):",
                f"        raise ValueError(f\"Parameter '{param_name}' cannot contain None values\")"
            ])
        
        # Dictionary parameter edge cases
        elif param.param_type == dict:
            edge_cases.append([
                f"    # Handle empty dictionary edge case for {param_name}",
                f"    if not {param_name}:",
                f"        # Consider if empty dictionary is valid",
                f"        pass  # Add specific empty dictionary handling if needed"
            ])
            
            if hasattr(param, 'required_keys') and param.required_keys:
                edge_cases.append([
                    f"    # Validate all required keys are present in {param_name}",
                    f"    missing_keys = set({param.required_keys}) - set({param_name}.keys())",
                    f"    if missing_keys:",
                    f"        raise KeyError(f\"Parameter '{param_name}' missing required keys: {{missing_keys}}\")"
                ])
        
        return edge_cases
    
    def _identify_function_edge_cases(self, function_spec: FunctionSpec, context_hints: List[str]) -> List[str]:
        """Identify edge cases specific to the function."""
        lines = []
        function_name = function_spec.name.lower()
        
        # File operation edge cases
        if any(hint in function_name for hint in ['file', 'read', 'write', 'save', 'load']):
            lines.extend([
                "    # Handle file operation edge cases",
                "    # Check for file locks, permissions, disk space, etc.",
                "    # This is a placeholder for file-specific edge case handling"
            ])
        
        # Mathematical operation edge cases
        if any(hint in function_name for hint in ['calculate', 'compute', 'math', 'divide', 'multiply']):
            lines.extend([
                "    # Handle mathematical operation edge cases",
                "    # Check for division by zero, overflow, underflow, etc.",
                "    # This is a placeholder for math-specific edge case handling"
            ])
        
        # Network operation edge cases
        if any(hint in function_name for hint in ['request', 'fetch', 'download', 'upload', 'connect']):
            lines.extend([
                "    # Handle network operation edge cases",
                "    # Check for timeouts, connection failures, rate limits, etc.",
                "    # This is a placeholder for network-specific edge case handling"
            ])
        
        # Database operation edge cases
        if any(hint in function_name for hint in ['query', 'insert', 'update', 'delete', 'database', 'db']):
            lines.extend([
                "    # Handle database operation edge cases",
                "    # Check for connection issues, transaction failures, etc.",
                "    # This is a placeholder for database-specific edge case handling"
            ])
        
        return lines
    
    def generate_robust_error_handling(self, function_spec: FunctionSpec,
                                     validation_level: ValidationLevel = ValidationLevel.COMPREHENSIVE,
                                     include_logging: bool = True,
                                     include_retry_logic: bool = False) -> str:
        """
        Generate comprehensive, production-ready error handling code.
        
        Args:
            function_spec: Function specification
            validation_level: Level of validation strictness
            include_logging: Whether to include logging
            include_retry_logic: Whether to include retry logic for transient errors
            
        Returns:
            String containing robust error handling code
        """
        lines = []
        
        # Import statements
        imports = ["import logging"]
        if include_retry_logic:
            imports.append("import time")
            imports.append("from functools import wraps")
        
        lines.extend(imports)
        lines.append("")
        
        # Logger setup
        if include_logging:
            lines.extend([
                "logger = logging.getLogger(__name__)",
                ""
            ])
        
        # Parameter validation
        if function_spec.parameters:
            spec = ErrorHandlingSpec(
                function_name=function_spec.name,
                parameters=function_spec.parameters,
                validation_level=validation_level,
                generate_logging=include_logging
            )
            
            param_validation = self.parameter_validator.generate_parameter_validation(
                function_spec.parameters, validation_level
            )
            if param_validation:
                lines.append(param_validation)
                lines.append("")
        
        # Edge case handling
        edge_case_handling = self.generate_edge_case_handling(function_spec)
        if edge_case_handling:
            lines.append(edge_case_handling)
            lines.append("")
        
        # Main try-catch block with retry logic
        if include_retry_logic:
            lines.extend([
                "max_retries = 3",
                "retry_delay = 1.0",
                "",
                "for attempt in range(max_retries + 1):",
                "    try:",
                "        # Main function implementation goes here",
                "        result = None  # Replace with actual implementation",
                "        ",
                "        if include_logging:",
                f"            logger.info(f\"Successfully executed {function_spec.name} on attempt {{attempt + 1}}\")",
                "        ",
                "        return result",
                "        ",
                "    except (ConnectionError, TimeoutError, MemoryError) as e:",
                "        if attempt < max_retries:",
                "            if include_logging:",
                f"                logger.warning(f\"Transient error in {function_spec.name}, attempt {{attempt + 1}}: {{e}}\")",
                "            time.sleep(retry_delay * (2 ** attempt))  # exponential backoff",
                "            continue",
                "        else:",
                "            if include_logging:",
                f"                logger.error(f\"Failed {function_spec.name} after {{max_retries + 1}} attempts: {{e}}\")",
                "            raise",
                "    except Exception as e:",
                "        if include_logging:",
                f"            logger.error(f\"Unexpected error in {function_spec.name}: {{e}}\", exc_info=True)",
                "        raise"
            ])
        else:
            lines.extend([
                "try:",
                "    # Main function implementation goes here",
                "    result = None  # Replace with actual implementation",
                "    ",
                "    if include_logging:",
                f"        logger.debug(f\"Successfully executed {function_spec.name}\")",
                "    ",
                "    return result",
                "    ",
                "except Exception as e:",
                "    if include_logging:",
                f"        logger.error(f\"Error in {function_spec.name}: {{e}}\", exc_info=True)",
                "    raise"
            ])
        
        return "\n".join(lines)