"""
Python Code Agent - An intelligent code generation system.

This package provides components for parsing natural language requirements
and generating high-quality Python code.
"""

__version__ = "1.0.0"
__author__ = "Python Code Agent"

# Import main agent class
from .agent import PythonCodeAgent

from .models import (
    CodeRequirement,
    CodeStructure,
    GeneratedCode,
    ValidationResult,
    FunctionSpec,
    ClassSpec,
    ModuleSpec,
    AgentConfiguration,
    CodeType,
)
from .exceptions import (
    AgentError,
    RequirementParsingError,
    CodeGenerationError,
    ValidationError,
    OptimizationError,
    TestGenerationError,
    ContextError,
    ConfigurationError,
)

__all__ = [
    "PythonCodeAgent",
    "CodeRequirement",
    "CodeStructure", 
    "GeneratedCode",
    "ValidationResult",
    "FunctionSpec",
    "ClassSpec",
    "ModuleSpec",
    "AgentConfiguration",
    "CodeType",
    "AgentError",
    "RequirementParsingError",
    "CodeGenerationError",
    "ValidationError",
    "OptimizationError",
    "TestGenerationError",
    "ContextError",
    "ConfigurationError",
]