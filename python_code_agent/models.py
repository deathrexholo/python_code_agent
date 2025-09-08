"""
Core data models for the Python Code Agent.

This module defines the primary data structures used throughout the agent
for representing requirements, code structures, and generated outputs.
"""

from dataclasses import dataclass, field
from typing import List, Optional, Any, Dict, Type
from enum import Enum


class CodeType(Enum):
    """Enumeration of supported code types."""
    FUNCTION = "function"
    CLASS = "class"
    MODULE = "module"
    APPLICATION = "application"


@dataclass
class Entity:
    """Represents an extracted entity from natural language requirements."""
    name: str
    entity_type: str
    attributes: Dict[str, Any] = field(default_factory=dict)


@dataclass
class Constraint:
    """Represents a constraint or requirement specification."""
    constraint_type: str
    description: str
    parameters: Dict[str, Any] = field(default_factory=dict)


@dataclass
class Parameter:
    """Represents a function or method parameter."""
    name: str
    param_type: Optional[Type] = None
    default_value: Optional[Any] = None
    description: str = ""
    required: bool = True
    
    # Validation constraints
    min_value: Optional[Any] = None
    max_value: Optional[Any] = None
    min_length: Optional[int] = None
    max_length: Optional[int] = None
    allow_empty: bool = True
    required_keys: Optional[List[str]] = None
    
    @property
    def type(self) -> Optional[Type]:
        """Alias for param_type for backward compatibility."""
        return self.param_type


@dataclass
class Attribute:
    """Represents a class attribute."""
    name: str
    attr_type: Optional[Type] = None
    default_value: Optional[Any] = None
    description: str = ""


@dataclass
class Import:
    """Represents an import statement."""
    module: str
    items: List[str] = field(default_factory=list)
    alias: Optional[str] = None
    is_from_import: bool = False


@dataclass
class Constant:
    """Represents a module-level constant."""
    name: str
    value: Any
    const_type: Optional[Type] = None
    description: str = ""


@dataclass
class Dependency:
    """Represents a code dependency."""
    name: str
    version: Optional[str] = None
    is_standard_library: bool = False
    import_path: str = ""


@dataclass
class ProjectContext:
    """Represents the context of an existing project."""
    project_path: str
    existing_modules: List[str] = field(default_factory=list)
    coding_style: Dict[str, Any] = field(default_factory=dict)
    dependencies: List[Dependency] = field(default_factory=list)


@dataclass
class FunctionSpec:
    """Specification for generating a function."""
    name: str
    parameters: List[Parameter] = field(default_factory=list)
    return_type: Optional[Type] = None
    docstring: str = ""
    implementation_notes: List[str] = field(default_factory=list)
    is_async: bool = False
    decorators: List[str] = field(default_factory=list)


@dataclass
class ClassSpec:
    """Specification for generating a class."""
    name: str
    base_classes: List[str] = field(default_factory=list)
    attributes: List[Attribute] = field(default_factory=list)
    methods: List[FunctionSpec] = field(default_factory=list)
    docstring: str = ""
    decorators: List[str] = field(default_factory=list)
    is_abstract: bool = False


@dataclass
class ModuleSpec:
    """Specification for generating a module."""
    name: str
    imports: List[Import] = field(default_factory=list)
    classes: List[ClassSpec] = field(default_factory=list)
    functions: List[FunctionSpec] = field(default_factory=list)
    constants: List[Constant] = field(default_factory=list)
    docstring: str = ""


@dataclass
class ApplicationSpec:
    """Specification for generating a complete application."""
    name: str
    description: str = ""
    entry_point: str = "main.py"
    modules: List[ModuleSpec] = field(default_factory=list)
    main_function: Optional[FunctionSpec] = None
    dependencies: List[Dependency] = field(default_factory=list)
    config_files: Dict[str, str] = field(default_factory=dict)  # filename -> content
    project_structure: Dict[str, List[str]] = field(default_factory=dict)  # directory -> files
    package_info: Dict[str, Any] = field(default_factory=dict)  # setup.py info
    readme_content: str = ""
    license_type: str = "MIT"
    python_version: str = "3.8"


@dataclass
class CodeRequirement:
    """Represents parsed requirements for code generation."""
    description: str
    code_type: CodeType
    entities: List[Entity] = field(default_factory=list)
    constraints: List[Constraint] = field(default_factory=list)
    context: Optional[ProjectContext] = None
    priority: int = 1
    complexity_score: float = 0.0


@dataclass
class ImplementationPlan:
    """Represents a plan for implementing code structure."""
    steps: List[str] = field(default_factory=list)
    dependencies: List[Dependency] = field(default_factory=list)
    estimated_complexity: float = 0.0
    design_patterns: List[str] = field(default_factory=list)


@dataclass
class CodeStructure:
    """Represents the analyzed structure for code generation."""
    modules: List[ModuleSpec] = field(default_factory=list)
    classes: List[ClassSpec] = field(default_factory=list)
    functions: List[FunctionSpec] = field(default_factory=list)
    dependencies: List[Dependency] = field(default_factory=list)
    implementation_plan: Optional[ImplementationPlan] = None


@dataclass
class CodeMetadata:
    """Metadata about generated code."""
    generation_timestamp: str
    agent_version: str
    complexity_score: float = 0.0
    performance_notes: List[str] = field(default_factory=list)
    optimization_applied: List[str] = field(default_factory=list)


@dataclass
class GeneratedCode:
    """Represents the final generated code output."""
    source_code: str
    tests: str = ""
    documentation: str = ""
    dependencies: List[str] = field(default_factory=list)
    metadata: CodeMetadata = field(default_factory=lambda: CodeMetadata("", ""))
    file_path: Optional[str] = None


@dataclass
class SyntaxError:
    """Represents a syntax error in generated code."""
    line_number: int
    column: int
    message: str
    error_type: str = "SyntaxError"


@dataclass
class Warning:
    """Represents a warning about generated code."""
    line_number: Optional[int]
    message: str
    warning_type: str = "Warning"
    severity: str = "medium"


@dataclass
class Suggestion:
    """Represents a suggestion for code improvement."""
    line_number: Optional[int]
    message: str
    suggestion_type: str = "improvement"
    priority: int = 1


@dataclass
class ValidationResult:
    """Results of code validation."""
    is_valid: bool
    syntax_errors: List[SyntaxError] = field(default_factory=list)
    warnings: List[Warning] = field(default_factory=list)
    suggestions: List[Suggestion] = field(default_factory=list)
    performance_score: float = 0.0
    maintainability_score: float = 0.0


@dataclass
class TestCase:
    """Represents a generated test case."""
    name: str
    test_function: str
    test_data: Dict[str, Any] = field(default_factory=dict)
    expected_outcome: Any = None
    description: str = ""


@dataclass
class CodeAnalysis:
    """Analysis results of existing codebase."""
    style_patterns: Dict[str, Any] = field(default_factory=dict)
    naming_conventions: Dict[str, str] = field(default_factory=dict)
    common_patterns: List[str] = field(default_factory=list)
    complexity_metrics: Dict[str, float] = field(default_factory=dict)


@dataclass
class CodingStandards:
    """Configuration for coding standards and style preferences."""
    max_line_length: int = 88
    indent_size: int = 4
    use_tabs: bool = False
    quote_style: str = "double"  # "single" or "double"
    trailing_commas: bool = True
    blank_lines_after_imports: int = 2
    blank_lines_after_class: int = 2
    blank_lines_after_function: int = 1
    naming_convention: Dict[str, str] = field(default_factory=lambda: {
        "function": "snake_case",
        "variable": "snake_case", 
        "class": "PascalCase",
        "constant": "UPPER_CASE",
        "module": "snake_case"
    })
    docstring_style: str = "google"  # "google", "numpy", "sphinx"
    type_hints: bool = True
    enforce_pep8: bool = True


@dataclass
class OutputPreferences:
    """Configuration for output format and structure preferences."""
    include_docstrings: bool = True
    include_type_hints: bool = True
    include_comments: bool = True
    generate_tests: bool = True
    test_framework: str = "unittest"  # "unittest", "pytest"
    include_examples: bool = False
    file_header_template: Optional[str] = None
    organize_imports: bool = True
    sort_imports: bool = True


@dataclass
class Template:
    """Represents a code generation template."""
    name: str
    content: str
    template_type: str  # "function", "class", "module", "test"
    variables: List[str] = field(default_factory=list)
    description: str = ""


@dataclass
class IntegrationSettings:
    """Settings for integrating with existing codebases."""
    respect_existing_style: bool = True
    auto_detect_standards: bool = True
    preserve_imports: bool = True
    avoid_name_conflicts: bool = True
    match_existing_patterns: bool = True
    compatibility_mode: bool = False


@dataclass
class AgentConfiguration:
    """Complete configuration for the Python Code Agent."""
    coding_standards: CodingStandards = field(default_factory=CodingStandards)
    output_preferences: OutputPreferences = field(default_factory=OutputPreferences)
    python_version: str = "3.8"
    custom_templates: Dict[str, Template] = field(default_factory=dict)
    integration_settings: IntegrationSettings = field(default_factory=IntegrationSettings)
    
    # Additional configuration options
    enable_optimization: bool = True
    enable_validation: bool = True
    enable_testing: bool = True
    debug_mode: bool = False
    log_level: str = "INFO"
    
    # File paths and directories
    template_directory: Optional[str] = None
    output_directory: Optional[str] = None
    config_file_path: Optional[str] = None
