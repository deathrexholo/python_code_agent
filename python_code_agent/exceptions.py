"""
Exception classes for the Python Code Agent.

This module defines the exception hierarchy used throughout the agent
for handling various error conditions during code generation.
"""


class AgentError(Exception):
    """
    Base exception for all Python Code Agent errors.
    
    This is the root exception class that all other agent-specific
    exceptions inherit from. It provides common functionality for
    error handling and reporting.
    """
    
    def __init__(self, message: str, error_code: str = None, details: dict = None):
        """
        Initialize the AgentError.
        
        Args:
            message: Human-readable error message
            error_code: Optional error code for programmatic handling
            details: Optional dictionary with additional error details
        """
        super().__init__(message)
        self.message = message
        self.error_code = error_code or "AGENT_ERROR"
        self.details = details or {}
    
    def __str__(self) -> str:
        """Return a string representation of the error."""
        if self.details:
            return f"{self.message} (Code: {self.error_code}, Details: {self.details})"
        return f"{self.message} (Code: {self.error_code})"


class RequirementParsingError(AgentError):
    """
    Raised when natural language requirements cannot be parsed or understood.
    
    This exception is thrown when the requirement parser encounters
    input that is too ambiguous, incomplete, or malformed to process.
    """
    
    def __init__(self, message: str, input_text: str = None, suggestions: list = None):
        """
        Initialize the RequirementParsingError.
        
        Args:
            message: Description of the parsing error
            input_text: The original input that caused the error
            suggestions: List of suggestions to fix the input
        """
        details = {}
        if input_text:
            details["input_text"] = input_text
        if suggestions:
            details["suggestions"] = suggestions
            
        super().__init__(message, "REQUIREMENT_PARSING_ERROR", details)
        self.input_text = input_text
        self.suggestions = suggestions or []


class CodeGenerationError(AgentError):
    """
    Raised when code generation fails for any reason.
    
    This exception covers failures in the code generation process,
    including template errors, invalid specifications, or generation
    logic failures.
    """
    
    def __init__(self, message: str, generation_stage: str = None, 
                 specification: dict = None, partial_code: str = None):
        """
        Initialize the CodeGenerationError.
        
        Args:
            message: Description of the generation error
            generation_stage: The stage where generation failed
            specification: The specification that caused the error
            partial_code: Any partially generated code
        """
        details = {}
        if generation_stage:
            details["generation_stage"] = generation_stage
        if specification:
            details["specification"] = specification
        if partial_code:
            details["partial_code"] = partial_code
            
        super().__init__(message, "CODE_GENERATION_ERROR", details)
        self.generation_stage = generation_stage
        self.specification = specification
        self.partial_code = partial_code


class ValidationError(AgentError):
    """
    Raised when generated code fails validation checks.
    
    This exception is thrown when the generated code has syntax errors,
    structural issues, or fails other validation criteria.
    """
    
    def __init__(self, message: str, validation_type: str = None,
                 code_snippet: str = None, line_number: int = None):
        """
        Initialize the ValidationError.
        
        Args:
            message: Description of the validation error
            validation_type: Type of validation that failed
            code_snippet: The code that failed validation
            line_number: Line number where the error occurred
        """
        details = {}
        if validation_type:
            details["validation_type"] = validation_type
        if code_snippet:
            details["code_snippet"] = code_snippet
        if line_number:
            details["line_number"] = line_number
            
        super().__init__(message, "VALIDATION_ERROR", details)
        self.validation_type = validation_type
        self.code_snippet = code_snippet
        self.line_number = line_number


class OptimizationError(AgentError):
    """
    Raised when code optimization fails.
    
    This exception is thrown when the optimization process encounters
    errors or produces invalid results.
    """
    
    def __init__(self, message: str, optimization_type: str = None,
                 original_code: str = None):
        """
        Initialize the OptimizationError.
        
        Args:
            message: Description of the optimization error
            optimization_type: Type of optimization that failed
            original_code: The original code before optimization
        """
        details = {}
        if optimization_type:
            details["optimization_type"] = optimization_type
        if original_code:
            details["original_code"] = original_code
            
        super().__init__(message, "OPTIMIZATION_ERROR", details)
        self.optimization_type = optimization_type
        self.original_code = original_code


class ContextError(AgentError):
    """
    Raised when context management or integration fails.
    
    This exception is thrown when there are issues with project context
    analysis, existing code integration, or compatibility checks.
    """
    
    def __init__(self, message: str, context_type: str = None,
                 project_path: str = None):
        """
        Initialize the ContextError.
        
        Args:
            message: Description of the context error
            context_type: Type of context operation that failed
            project_path: Path to the project that caused the error
        """
        details = {}
        if context_type:
            details["context_type"] = context_type
        if project_path:
            details["project_path"] = project_path
            
        super().__init__(message, "CONTEXT_ERROR", details)
        self.context_type = context_type
        self.project_path = project_path


class DependencyError(AgentError):
    """
    Raised when dependency resolution or management fails.
    
    This exception is thrown when there are issues with resolving
    imports, managing dependencies, or handling version conflicts.
    """
    
    def __init__(self, message: str, dependency_name: str = None,
                 conflict_details: dict = None):
        """
        Initialize the DependencyError.
        
        Args:
            message: Description of the dependency error
            dependency_name: Name of the problematic dependency
            conflict_details: Details about dependency conflicts
        """
        details = {}
        if dependency_name:
            details["dependency_name"] = dependency_name
        if conflict_details:
            details["conflict_details"] = conflict_details
            
        super().__init__(message, "DEPENDENCY_ERROR", details)
        self.dependency_name = dependency_name
        self.conflict_details = conflict_details or {}


class TestGenerationError(AgentError):
    """
    Raised when test generation fails.
    
    This exception is thrown when the test generator cannot create
    appropriate tests for the generated code.
    """
    
    def __init__(self, message: str, test_type: str = None,
                 target_code: str = None):
        """
        Initialize the TestGenerationError.
        
        Args:
            message: Description of the test generation error
            test_type: Type of test that failed to generate
            target_code: The code for which tests were being generated
        """
        details = {}
        if test_type:
            details["test_type"] = test_type
        if target_code:
            details["target_code"] = target_code
            
        super().__init__(message, "TEST_GENERATION_ERROR", details)
        self.test_type = test_type
        self.target_code = target_code


class ConfigurationError(AgentError):
    """
    Raised when configuration loading, validation, or application fails.
    
    This exception is thrown when there are issues with configuration
    files, invalid settings, or configuration-related operations.
    """
    
    def __init__(self, message: str, config_file: str = None,
                 invalid_setting: str = None):
        """
        Initialize the ConfigurationError.
        
        Args:
            message: Description of the configuration error
            config_file: Path to the configuration file that caused the error
            invalid_setting: Name of the invalid configuration setting
        """
        details = {}
        if config_file:
            details["config_file"] = config_file
        if invalid_setting:
            details["invalid_setting"] = invalid_setting
            
        super().__init__(message, "CONFIGURATION_ERROR", details)
        self.config_file = config_file
        self.invalid_setting = invalid_setting