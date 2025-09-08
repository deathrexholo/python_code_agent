"""
Main Python Code Agent orchestrator.

This module contains the PythonCodeAgent class that coordinates all components
to provide a complete pipeline from natural language input to generated code.
"""

import logging
from typing import Optional, Dict, Any, List
from datetime import datetime

from .models import (
    CodeRequirement, CodeStructure, GeneratedCode, ValidationResult,
    AgentConfiguration, CodeMetadata, ProjectContext, ApplicationSpec,
    CodeType, Dependency, FunctionSpec
)
from .exceptions import AgentError
from .parser.requirement_parser import RequirementParser
from .analyzer.code_structure_analyzer import CodeStructureAnalyzer
from .generator.code_generator import CodeGenerator
from .validator.syntax_validator import SyntaxValidator
from .testing.test_generator import TestGenerator
from .optimizer.code_optimizer import CodeOptimizer
from .context.context_manager import ContextManager
from .config.configuration_manager import ConfigurationManager
from .quality.quality_analyzer import QualityAnalyzer


class PythonCodeAgent:
    """
    Main orchestrator for the Python Code Agent.
    
    This class coordinates all components to provide a complete pipeline
    from natural language requirements to generated, validated, and tested code.
    """
    
    def __init__(self, config_path: Optional[str] = None):
        """
        Initialize the Python Code Agent.
        
        Args:
            config_path: Optional path to configuration file
        """
        # Initialize configuration manager and load configuration
        self.config_manager = ConfigurationManager(config_path)
        self.config = self.config_manager.load_configuration()
        
        # Initialize logging
        self._setup_logging()
        
        # Initialize all components
        self.requirement_parser = RequirementParser()
        self.structure_analyzer = CodeStructureAnalyzer()
        self.code_generator = CodeGenerator()
        self.syntax_validator = SyntaxValidator()
        self.test_generator = TestGenerator()
        self.code_optimizer = CodeOptimizer()
        self.context_manager = ContextManager()
        self.quality_analyzer = QualityAnalyzer(self.config.coding_standards)
        
        # Current project context
        self.project_context: Optional[ProjectContext] = None
        
        self.logger.info("Python Code Agent initialized successfully")
    
    def generate_code(self, natural_language_input: str, 
                     project_path: Optional[str] = None) -> GeneratedCode:
        """
        Generate code from natural language input.
        
        This is the main entry point that orchestrates the complete pipeline:
        1. Parse requirements from natural language
        2. Analyze code structure
        3. Generate code
        4. Validate syntax
        5. Generate tests (if enabled)
        6. Optimize code (if enabled)
        
        Args:
            natural_language_input: Natural language description of requirements
            project_path: Optional path to existing project for context
            
        Returns:
            GeneratedCode: Complete generated code with tests and metadata
            
        Raises:
            AgentError: If code generation fails at any stage
        """
        try:
            self.logger.info("Starting code generation pipeline")
            self.logger.debug(f"Input: {natural_language_input[:100]}...")
            
            # Load project context if provided
            if project_path:
                self.project_context = self.context_manager.load_project_context(project_path)
                self.logger.info(f"Loaded project context from {project_path}")
            
            # Stage 1: Parse requirements
            self.logger.info("Stage 1: Parsing requirements")
            requirements = self.requirement_parser.parse_requirements(natural_language_input)
            requirements.context = self.project_context
            self.logger.debug(f"Parsed requirements: {requirements.code_type.value}")
            
            # Stage 2: Analyze code structure
            self.logger.info("Stage 2: Analyzing code structure")
            structure = self.structure_analyzer.analyze_structure(requirements)
            self.logger.debug(f"Analyzed structure with {len(structure.functions)} functions, "
                            f"{len(structure.classes)} classes")
            
            # Stage 3: Generate code
            self.logger.info("Stage 3: Generating code")
            source_code = self._generate_source_code(structure)
            self.logger.debug(f"Generated {len(source_code)} characters of code")
            
            # Stage 4: Validate syntax
            if self.config.enable_validation:
                self.logger.info("Stage 4: Validating syntax")
                validation_result = self.syntax_validator.validate_syntax(source_code)
                if not validation_result.is_valid:
                    error_msg = f"Generated code has syntax errors: {validation_result.syntax_errors}"
                    self.logger.error(error_msg)
                    raise AgentError(error_msg)
                self.logger.debug("Code validation passed")
            
            # Stage 5: Generate tests
            tests = ""
            if self.config.enable_testing:
                self.logger.info("Stage 5: Generating tests")
                tests = self._generate_tests(source_code, structure)
                self.logger.debug(f"Generated {len(tests)} characters of test code")
            
            # Stage 6: Optimize code
            if self.config.enable_optimization:
                self.logger.info("Stage 6: Optimizing code")
                source_code = self.code_optimizer.optimize_performance(source_code)
                source_code = self.code_optimizer.improve_readability(source_code)
                self.logger.debug("Code optimization completed")
            
            # Stage 7: Apply project-specific styling
            if self.project_context:
                self.logger.info("Stage 7: Applying project styling")
                source_code = self.context_manager.apply_consistent_style(
                    source_code, self.project_context
                )
                self.logger.debug("Project styling applied")
            
            # Create metadata
            metadata = CodeMetadata(
                generation_timestamp=datetime.now().isoformat(),
                agent_version="1.0.0",
                complexity_score=requirements.complexity_score,
                performance_notes=[],
                optimization_applied=[]
            )
            
            # Create final result
            result = GeneratedCode(
                source_code=source_code,
                tests=tests,
                documentation=self._generate_documentation(requirements, structure),
                dependencies=self._extract_dependencies(structure),
                metadata=metadata
            )
            
            self.logger.info("Code generation pipeline completed successfully")
            return result
            
        except Exception as e:
            self.logger.error(f"Code generation failed: {str(e)}")
            if isinstance(e, AgentError):
                raise
            raise AgentError(f"Code generation pipeline failed: {str(e)}")
    
    def validate_code(self, code: str) -> ValidationResult:
        """
        Validate generated or existing code.
        
        Args:
            code: Code to validate
            
        Returns:
            ValidationResult: Validation results
        """
        try:
            self.logger.info("Validating code")
            result = self.syntax_validator.validate_syntax(code)
            self.logger.debug(f"Validation completed: valid={result.is_valid}")
            return result
        except Exception as e:
            self.logger.error(f"Code validation failed: {str(e)}")
            raise AgentError(f"Code validation failed: {str(e)}")
    
    def optimize_code(self, code: str) -> str:
        """
        Optimize existing code for performance and readability.
        
        Args:
            code: Code to optimize
            
        Returns:
            str: Optimized code
        """
        try:
            self.logger.info("Optimizing code")
            optimized = self.code_optimizer.optimize_performance(code)
            optimized = self.code_optimizer.improve_readability(optimized)
            optimized = self.code_optimizer.apply_best_practices(optimized)
            self.logger.debug("Code optimization completed")
            return optimized
        except Exception as e:
            self.logger.error(f"Code optimization failed: {str(e)}")
            raise AgentError(f"Code optimization failed: {str(e)}")
    
    def generate_tests_for_code(self, code: str) -> str:
        """
        Generate tests for existing code.
        
        Args:
            code: Code to generate tests for
            
        Returns:
            str: Generated test code
        """
        try:
            self.logger.info("Generating tests for existing code")
            # Parse the code to create a basic spec
            requirements = self.requirement_parser.parse_requirements(
                f"Generate tests for the following code:\n{code}"
            )
            structure = self.structure_analyzer.analyze_structure(requirements)
            tests = self._generate_tests(code, structure)
            self.logger.debug("Test generation completed")
            return tests
        except Exception as e:
            self.logger.error(f"Test generation failed: {str(e)}")
            raise AgentError(f"Test generation failed: {str(e)}")
    
    def analyze_code_quality(self, source_code: str, test_code: str = "") -> Dict[str, Any]:
        """
        Perform comprehensive quality analysis on code.
        
        Args:
            source_code: The source code to analyze
            test_code: Optional test code for coverage analysis
            
        Returns:
            Dict[str, Any]: Comprehensive quality analysis report
        """
        try:
            self.logger.info("Performing comprehensive code quality analysis")
            quality_report = self.quality_analyzer.analyze_code_quality(source_code, test_code)
            self.logger.debug(f"Quality analysis completed. Overall score: {quality_report.overall_score:.1f}")
            return quality_report.to_dict()
        except Exception as e:
            self.logger.error(f"Quality analysis failed: {str(e)}")
            raise AgentError(f"Quality analysis failed: {str(e)}")
    
    def collect_code_metrics(self, source_code: str) -> Dict[str, Any]:
        """
        Collect comprehensive code metrics.
        
        Args:
            source_code: The source code to analyze
            
        Returns:
            Dict[str, Any]: Code metrics
        """
        try:
            self.logger.info("Collecting code metrics")
            metrics = self.quality_analyzer.analyze_metrics_only(source_code)
            self.logger.debug("Code metrics collection completed")
            return metrics
        except Exception as e:
            self.logger.error(f"Metrics collection failed: {str(e)}")
            raise AgentError(f"Metrics collection failed: {str(e)}")
    
    def analyze_test_coverage(self, source_code: str, test_code: str) -> Dict[str, Any]:
        """
        Analyze test coverage for code.
        
        Args:
            source_code: The source code to analyze
            test_code: The test code for coverage analysis
            
        Returns:
            Dict[str, Any]: Coverage analysis results
        """
        try:
            self.logger.info("Analyzing test coverage")
            coverage_report = self.quality_analyzer.analyze_coverage_only(source_code, test_code)
            self.logger.debug(f"Coverage analysis completed")
            return coverage_report
        except Exception as e:
            self.logger.error(f"Coverage analysis failed: {str(e)}")
            raise AgentError(f"Coverage analysis failed: {str(e)}")
    
    def validate_coding_standards(self, source_code: str) -> Dict[str, Any]:
        """
        Validate coding standards compliance.
        
        Args:
            source_code: The source code to validate
            
        Returns:
            Dict[str, Any]: Standards compliance results
        """
        try:
            self.logger.info("Validating coding standards compliance")
            compliance_report = self.quality_analyzer.validate_standards_only(source_code)
            self.logger.debug(f"Standards validation completed")
            return compliance_report
        except Exception as e:
            self.logger.error(f"Standards validation failed: {str(e)}")
            raise AgentError(f"Standards validation failed: {str(e)}")
    
    def calculate_maintainability_score(self, source_code: str) -> float:
        """
        Calculate maintainability score for code.
        
        Args:
            source_code: The source code to analyze
            
        Returns:
            float: Maintainability score (0-100)
        """
        try:
            self.logger.info("Calculating maintainability score")
            score = self.quality_analyzer.maintainability_scorer.calculate_score(source_code)
            self.logger.debug(f"Maintainability score: {score:.1f}")
            return score
        except Exception as e:
            self.logger.error(f"Maintainability calculation failed: {str(e)}")
            raise AgentError(f"Maintainability calculation failed: {str(e)}")
    
    def generate_application(self, natural_language_input: str, 
                           project_path: Optional[str] = None) -> Dict[str, str]:
        """
        Generate a complete application from natural language input.
        
        This method creates a full application structure including:
        - Main entry point file
        - Module files
        - Configuration files (setup.py, requirements.txt)
        - Documentation (README.md)
        - Package structure (__init__.py)
        
        Args:
            natural_language_input: Natural language description of the application
            project_path: Optional path to existing project for context
            
        Returns:
            Dict[str, str]: Dictionary mapping file paths to generated content
            
        Raises:
            AgentError: If application generation fails
        """
        try:
            self.logger.info("Starting application generation pipeline")
            self.logger.debug(f"Input: {natural_language_input[:100]}...")
            
            # Load project context if provided
            if project_path:
                self.project_context = self.context_manager.load_project_context(project_path)
                self.logger.info(f"Loaded project context from {project_path}")
            
            # Stage 1: Parse requirements (ensure it's for an application)
            self.logger.info("Stage 1: Parsing application requirements")
            requirements = self.requirement_parser.parse_requirements(natural_language_input)
            
            # Force code type to APPLICATION for this method
            requirements.code_type = CodeType.APPLICATION
            requirements.context = self.project_context
            self.logger.debug("Parsed requirements for application generation")
            
            # Stage 2: Analyze code structure
            self.logger.info("Stage 2: Analyzing application structure")
            structure = self.structure_analyzer.analyze_structure(requirements)
            self.logger.debug(f"Analyzed structure with {len(structure.modules)} modules")
            
            # Stage 3: Create application specification
            self.logger.info("Stage 3: Creating application specification")
            app_spec = self._create_application_spec(requirements, structure)
            self.logger.debug(f"Created application spec: {app_spec.name}")
            
            # Stage 4: Generate application files
            self.logger.info("Stage 4: Generating application files")
            generated_files = self.code_generator.generate_application(app_spec)
            self.logger.debug(f"Generated {len(generated_files)} files")
            
            # Stage 5: Validate generated files (if enabled)
            if self.config.enable_validation:
                self.logger.info("Stage 5: Validating generated files")
                self._validate_application_files(generated_files)
                self.logger.debug("Application validation passed")
            
            # Stage 6: Generate tests for application (if enabled)
            if self.config.enable_testing:
                self.logger.info("Stage 6: Generating application tests")
                test_files = self._generate_application_tests(generated_files, structure)
                generated_files.update(test_files)
                self.logger.debug(f"Generated {len(test_files)} test files")
            
            # Stage 7: Apply project-specific styling (if context available)
            if self.project_context:
                self.logger.info("Stage 7: Applying project styling to application")
                generated_files = self._apply_styling_to_files(generated_files)
                self.logger.debug("Project styling applied to all files")
            
            self.logger.info("Application generation pipeline completed successfully")
            return generated_files
            
        except Exception as e:
            self.logger.error(f"Application generation failed: {str(e)}")
            if isinstance(e, AgentError):
                raise
            raise AgentError(f"Application generation pipeline failed: {str(e)}")
    
    def set_project_context(self, project_path: str) -> None:
        """
        Set the project context for code generation.
        
        Args:
            project_path: Path to the project directory
        """
        try:
            self.logger.info(f"Setting project context: {project_path}")
            self.project_context = self.context_manager.load_project_context(project_path)
            self.logger.debug("Project context loaded successfully")
        except Exception as e:
            self.logger.error(f"Failed to set project context: {str(e)}")
            raise AgentError(f"Failed to set project context: {str(e)}")
    
    def get_configuration(self) -> AgentConfiguration:
        """
        Get current agent configuration.
        
        Returns:
            AgentConfiguration: Current configuration
        """
        return self.config
    
    def update_configuration(self, **kwargs) -> None:
        """
        Update agent configuration.
        
        Args:
            **kwargs: Configuration parameters to update
        """
        try:
            self.logger.info("Updating configuration")
            
            # Update configuration fields
            for key, value in kwargs.items():
                if hasattr(self.config, key):
                    setattr(self.config, key, value)
                    self.logger.debug(f"Updated {key} = {value}")
                else:
                    self.logger.warning(f"Unknown configuration key: {key}")
            
            # Re-validate configuration
            self.config_manager._validate_configuration(self.config)
            
            # Update logging if log level changed
            if 'log_level' in kwargs:
                self._setup_logging()
            
            self.logger.info("Configuration updated successfully")
            
        except Exception as e:
            self.logger.error(f"Configuration update failed: {str(e)}")
            raise AgentError(f"Configuration update failed: {str(e)}")
    
    def save_configuration(self, config_path: Optional[str] = None) -> None:
        """
        Save current configuration to file.
        
        Args:
            config_path: Optional path to save configuration
        """
        try:
            self.logger.info("Saving configuration")
            self.config_manager.save_configuration(self.config, config_path)
            self.logger.debug("Configuration saved successfully")
        except Exception as e:
            self.logger.error(f"Configuration save failed: {str(e)}")
            raise AgentError(f"Configuration save failed: {str(e)}")
    
    def _generate_source_code(self, structure: CodeStructure) -> str:
        """Generate source code from structure."""
        code_parts = []
        
        # Generate functions
        for func_spec in structure.functions:
            if func_spec.name == "__main_guard__":
                # Special handling for main guard
                guard_code = 'if __name__ == "__main__":\n    main()'
                code_parts.append(guard_code)
            else:
                func_code = self.code_generator.generate_function(func_spec)
                code_parts.append(func_code)
        
        # Generate classes
        for class_spec in structure.classes:
            class_code = self.code_generator.generate_class(class_spec)
            code_parts.append(class_code)
        
        # Generate modules
        for module_spec in structure.modules:
            module_code = self.code_generator.generate_module(module_spec)
            code_parts.append(module_code)
        
        return "\n\n".join(code_parts)
    
    def _generate_tests(self, source_code: str, structure: CodeStructure) -> str:
        """Generate tests for the source code."""
        test_parts = []
        
        # Generate tests for functions
        for func_spec in structure.functions:
            try:
                func_tests = self.test_generator.generate_unit_tests(source_code, func_spec)
                test_parts.append(func_tests)
            except Exception as e:
                self.logger.warning(f"Failed to generate tests for function {func_spec.name}: {e}")
        
        # Generate tests for classes
        for class_spec in structure.classes:
            try:
                class_tests = self.test_generator.generate_unit_tests(source_code, class_spec)
                test_parts.append(class_tests)
            except Exception as e:
                self.logger.warning(f"Failed to generate tests for class {class_spec.name}: {e}")
        
        # Generate tests for modules
        for module_spec in structure.modules:
            try:
                module_tests = self.test_generator.generate_unit_tests(source_code, module_spec)
                test_parts.append(module_tests)
            except Exception as e:
                self.logger.warning(f"Failed to generate tests for module {module_spec.name}: {e}")
        
        return "\n\n".join(test_parts) if test_parts else ""
    
    def _generate_documentation(self, requirements: CodeRequirement, 
                              structure: CodeStructure) -> str:
        """Generate documentation for the code."""
        doc_parts = [
            f"# Generated Code Documentation",
            f"",
            f"## Description",
            f"{requirements.description}",
            f"",
            f"## Code Type",
            f"{requirements.code_type.value}",
            f"",
            f"## Structure",
            f"- Functions: {len(structure.functions)}",
            f"- Classes: {len(structure.classes)}",
            f"- Modules: {len(structure.modules)}",
            f"- Dependencies: {len(structure.dependencies)}",
            f""
        ]
        
        if structure.functions:
            doc_parts.extend([
                "## Functions",
                ""
            ])
            for func_spec in structure.functions:
                doc_parts.extend([
                    f"### {func_spec.name}",
                    f"{func_spec.docstring}",
                    ""
                ])
        
        if structure.classes:
            doc_parts.extend([
                "## Classes",
                ""
            ])
            for class_spec in structure.classes:
                doc_parts.extend([
                    f"### {class_spec.name}",
                    f"{class_spec.docstring}",
                    ""
                ])
        
        return "\n".join(doc_parts)
    
    def _extract_dependencies(self, structure: CodeStructure) -> List[str]:
        """Extract dependency names from structure."""
        return [dep.name for dep in structure.dependencies]
    
    def _create_application_spec(self, requirements: CodeRequirement, 
                               structure: CodeStructure) -> ApplicationSpec:
        """
        Create an application specification from requirements and structure.
        
        Args:
            requirements: Parsed requirements
            structure: Analyzed code structure
            
        Returns:
            ApplicationSpec: Application specification
        """
        # Extract application name from description or use default
        app_name = self._extract_app_name(requirements.description)
        
        # Create main function if not present in structure
        main_function = None
        for func_spec in structure.functions:
            if func_spec.name == "main":
                main_function = func_spec
                break
        
        if not main_function:
            main_function = FunctionSpec(
                name="main",
                parameters=[],
                return_type=None,
                docstring="Main entry point for the application.",
                implementation_notes=[
                    "Initialize the application",
                    "Set up configuration", 
                    "Start main application logic"
                ]
            )
        
        # Create package info
        package_info = {
            "name": app_name,
            "version": "0.1.0",
            "author": "Generated by Python Code Agent",
            "description": requirements.description,
            "url": ""
        }
        
        return ApplicationSpec(
            name=app_name,
            description=requirements.description,
            entry_point="main.py",
            modules=structure.modules,
            main_function=main_function,
            dependencies=structure.dependencies,
            package_info=package_info,
            python_version=self.config.python_version
        )
    
    def _extract_app_name(self, description: str) -> str:
        """
        Extract application name from description.
        
        Args:
            description: Application description
            
        Returns:
            str: Extracted or generated application name
        """
        # Simple extraction - look for common patterns
        words = description.lower().split()
        
        # Look for "called" or "named" patterns first (highest priority)
        if "called" in words:
            idx = words.index("called")
            if idx + 1 < len(words):
                return words[idx + 1].replace(" ", "_")
        
        if "named" in words:
            idx = words.index("named")
            if idx + 1 < len(words):
                return words[idx + 1].replace(" ", "_")
        
        # Look for patterns like "create a calculator app" or "build a web server"
        app_keywords = ["app", "application", "program", "tool", "system", "service", "server", "manager"]
        
        for i, word in enumerate(words):
            if word in app_keywords and i > 0:
                # Take the word before the app keyword
                return words[i-1].replace(" ", "_")
        
        # Look for specific application types
        app_types = ["calculator", "web", "todo", "task", "file", "chat", "blog", "server"]
        for word in words:
            if word in app_types:
                return word
        
        # Default fallback
        return "generated_app"
    
    def _validate_application_files(self, generated_files: Dict[str, str]) -> None:
        """
        Validate all generated application files.
        
        Args:
            generated_files: Dictionary of file paths to content
            
        Raises:
            AgentError: If validation fails
        """
        validation_errors = []
        
        for file_path, content in generated_files.items():
            if file_path.endswith('.py'):
                try:
                    validation_result = self.syntax_validator.validate_syntax(content)
                    if not validation_result.is_valid:
                        validation_errors.extend([
                            f"{file_path}: {error.message}" 
                            for error in validation_result.syntax_errors
                        ])
                except Exception as e:
                    validation_errors.append(f"{file_path}: Validation failed - {str(e)}")
        
        if validation_errors:
            error_msg = f"Application validation failed:\n" + "\n".join(validation_errors)
            raise AgentError(error_msg)
    
    def _generate_application_tests(self, generated_files: Dict[str, str], 
                                  structure: CodeStructure) -> Dict[str, str]:
        """
        Generate test files for the application.
        
        Args:
            generated_files: Generated application files
            structure: Code structure
            
        Returns:
            Dict[str, str]: Test files mapping
        """
        test_files = {}
        
        # Generate tests for each Python file
        for file_path, content in generated_files.items():
            if file_path.endswith('.py') and file_path != '__init__.py':
                try:
                    # Generate test file name
                    test_file_name = f"test_{file_path}"
                    
                    # Generate tests for the file content
                    test_content = self.test_generator.generate_unit_tests(content, structure)
                    
                    if test_content:
                        test_files[test_file_name] = test_content
                        
                except Exception as e:
                    self.logger.warning(f"Failed to generate tests for {file_path}: {e}")
        
        return test_files
    
    def _apply_styling_to_files(self, generated_files: Dict[str, str]) -> Dict[str, str]:
        """
        Apply project-specific styling to all generated files.
        
        Args:
            generated_files: Generated files
            
        Returns:
            Dict[str, str]: Styled files
        """
        styled_files = {}
        
        for file_path, content in generated_files.items():
            if file_path.endswith('.py'):
                try:
                    styled_content = self.context_manager.apply_consistent_style(
                        content, self.project_context
                    )
                    styled_files[file_path] = styled_content
                except Exception as e:
                    self.logger.warning(f"Failed to apply styling to {file_path}: {e}")
                    styled_files[file_path] = content
            else:
                styled_files[file_path] = content
        
        return styled_files
    
    def _setup_logging(self) -> None:
        """Setup logging configuration."""
        log_level = getattr(logging, self.config.log_level.upper(), logging.INFO)
        
        # Configure logger
        self.logger = logging.getLogger('PythonCodeAgent')
        self.logger.setLevel(log_level)
        
        # Remove existing handlers
        for handler in self.logger.handlers[:]:
            self.logger.removeHandler(handler)
        
        # Create console handler
        console_handler = logging.StreamHandler()
        console_handler.setLevel(log_level)
        
        # Create formatter
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        console_handler.setFormatter(formatter)
        
        # Add handler to logger
        self.logger.addHandler(console_handler)
        
        # Prevent propagation to root logger
        self.logger.propagate = False