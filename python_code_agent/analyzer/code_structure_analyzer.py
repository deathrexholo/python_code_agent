"""
Code structure analyzer for determining optimal code organization.

This module contains the CodeStructureAnalyzer class that analyzes requirements
and determines the optimal code structure for generation.
"""

from typing import List, Dict, Set, Optional
import re
from ..models import (
    CodeRequirement, CodeStructure, Dependency, ImplementationPlan,
    CodeType, FunctionSpec, ClassSpec, ModuleSpec, Entity, Parameter,
    Attribute, Import
)
from ..exceptions import AgentError
from .dependency_resolver import DependencyResolver


class CodeStructureAnalyzer:
    """
    Analyzer for determining optimal code structure from requirements.
    
    This class analyzes parsed requirements and creates an optimal code structure
    plan including modules, classes, functions, and their relationships.
    """
    
    def __init__(self):
        """Initialize the code structure analyzer."""
        self._design_patterns = {
            'singleton': ['manager', 'controller', 'service'],
            'factory': ['create', 'build', 'make', 'generate'],
            'observer': ['notify', 'subscribe', 'listen', 'event'],
            'strategy': ['algorithm', 'method', 'approach', 'strategy'],
            'decorator': ['enhance', 'extend', 'wrap', 'modify']
        }
        
        self._complexity_weights = {
            CodeType.FUNCTION: 1.0,
            CodeType.CLASS: 2.0,
            CodeType.MODULE: 3.0,
            CodeType.APPLICATION: 5.0
        }
        
        self._dependency_resolver = DependencyResolver()
    
    def analyze_structure(self, requirement: CodeRequirement) -> CodeStructure:
        """
        Analyze requirements and determine optimal code structure.
        
        Args:
            requirement: The parsed requirements
            
        Returns:
            CodeStructure: Analyzed code structure
            
        Raises:
            AgentError: If analysis fails
        """
        try:
            structure = CodeStructure()
            
            # Analyze based on code type
            if requirement.code_type == CodeType.FUNCTION:
                structure.functions = self._analyze_functions(requirement)
            elif requirement.code_type == CodeType.CLASS:
                structure.classes = self._analyze_classes(requirement)
            elif requirement.code_type == CodeType.MODULE:
                structure.modules = self._analyze_modules(requirement)
            elif requirement.code_type == CodeType.APPLICATION:
                structure = self._analyze_application(requirement)
            
            # Determine basic dependencies
            structure.dependencies = self._analyze_basic_dependencies(requirement, structure)
            
            # Create implementation plan
            structure.implementation_plan = self.plan_implementation(structure)
            
            return structure
            
        except Exception as e:
            raise AgentError(f"Failed to analyze code structure: {str(e)}")
    
    def determine_dependencies(self, structure: CodeStructure) -> List[Dependency]:
        """
        Determine required dependencies for the code structure.
        
        Args:
            structure: The code structure to analyze
            
        Returns:
            List[Dependency]: Required dependencies
        """
        return self._dependency_resolver.resolve_dependencies(structure)
    
    def plan_implementation(self, structure: CodeStructure) -> ImplementationPlan:
        """
        Create an implementation plan for the code structure.
        
        Args:
            structure: The code structure to plan for
            
        Returns:
            ImplementationPlan: The implementation plan
        """
        plan = ImplementationPlan()
        
        # Calculate complexity
        complexity = self._calculate_complexity(structure)
        plan.estimated_complexity = complexity
        
        # Determine design patterns
        plan.design_patterns = self._identify_design_patterns(structure)
        
        # Create implementation steps
        plan.steps = self._create_implementation_steps(structure)
        
        # Set dependencies
        plan.dependencies = structure.dependencies
        
        return plan
    
    def _analyze_functions(self, requirement: CodeRequirement) -> List[FunctionSpec]:
        """Analyze requirements for function generation."""
        functions = []
        
        for entity in requirement.entities:
            if entity.entity_type == 'function':
                func_spec = FunctionSpec(
                    name=entity.name,
                    docstring=f"Generated function for {entity.name}"
                )
                
                # Extract parameters from entity attributes
                if 'parameters' in entity.attributes:
                    for param_info in entity.attributes['parameters']:
                        param = Parameter(
                            name=param_info.get('name', 'param'),
                            description=param_info.get('description', '')
                        )
                        func_spec.parameters.append(param)
                
                # Check for async patterns
                if any(keyword in requirement.description.lower() 
                       for keyword in ['async', 'await', 'asynchronous']):
                    func_spec.is_async = True
                
                functions.append(func_spec)
        
        # If no functions found in entities, create one from description
        if not functions:
            func_name = self._extract_function_name(requirement.description)
            functions.append(FunctionSpec(
                name=func_name,
                docstring=f"Function generated from: {requirement.description[:100]}..."
            ))
        
        return functions
    
    def _analyze_classes(self, requirement: CodeRequirement) -> List[ClassSpec]:
        """Analyze requirements for class generation."""
        classes = []
        
        # Find class entities
        class_entities = [e for e in requirement.entities if e.entity_type in ['class', 'class_name']]
        method_entities = [e for e in requirement.entities if e.entity_type in ['method', 'method_name']]
        attribute_entities = [e for e in requirement.entities if e.entity_type in ['attribute', 'attribute_name']]
        
        for entity in class_entities:
            class_spec = ClassSpec(
                name=entity.name,
                docstring=f"Generated class for {entity.name}"
            )
            
            # Extract methods from entity attributes
            if 'methods' in entity.attributes:
                for method_info in entity.attributes['methods']:
                    method = FunctionSpec(
                        name=method_info.get('name', 'method'),
                        docstring=method_info.get('description', '')
                    )
                    class_spec.methods.append(method)
            
            # Extract attributes
            if 'attributes' in entity.attributes:
                for attr_info in entity.attributes['attributes']:
                    attr = Attribute(
                        name=attr_info.get('name', 'attr'),
                        description=attr_info.get('description', '')
                    )
                    class_spec.attributes.append(attr)
            
            # Check for inheritance
            if 'base_classes' in entity.attributes:
                class_spec.base_classes = entity.attributes['base_classes']
            
            classes.append(class_spec)
        
        # If no classes found in entities, create one from description
        if not classes:
            class_name = self._extract_class_name(requirement.description)
            class_spec = ClassSpec(
                name=class_name,
                docstring=f"Class generated from: {requirement.description[:100]}..."
            )
            classes.append(class_spec)
        
        # Add methods to the first class if methods were found but no class-specific methods
        if classes and method_entities:
            main_class = classes[0]
            if not main_class.methods:  # Only add if no methods already exist
                for method_entity in method_entities:
                    method = FunctionSpec(
                        name=method_entity.name,
                        docstring=f"Method for {method_entity.name}"
                    )
                    main_class.methods.append(method)
        
        # Add attributes to the first class if attributes were found
        if classes and attribute_entities:
            main_class = classes[0]
            if not main_class.attributes:  # Only add if no attributes already exist
                for attr_entity in attribute_entities:
                    attr = Attribute(
                        name=attr_entity.name,
                        description=f"Attribute for {attr_entity.name}"
                    )
                    main_class.attributes.append(attr)
        
        return classes
    
    def _analyze_modules(self, requirement: CodeRequirement) -> List[ModuleSpec]:
        """Analyze requirements for module generation."""
        modules = []
        
        # Create a module spec that can contain both classes and functions
        module_name = self._extract_module_name(requirement.description)
        module_spec = ModuleSpec(
            name=module_name,
            docstring=f"Module generated from: {requirement.description[:100]}..."
        )
        
        # Add functions and classes from entities
        for entity in requirement.entities:
            if entity.entity_type == 'function':
                func_spec = self._create_function_spec_from_entity(entity)
                module_spec.functions.append(func_spec)
            elif entity.entity_type == 'class':
                class_spec = self._create_class_spec_from_entity(entity)
                module_spec.classes.append(class_spec)
        
        modules.append(module_spec)
        return modules
    
    def _analyze_application(self, requirement: CodeRequirement) -> CodeStructure:
        """Analyze requirements for application generation."""
        structure = CodeStructure()
        
        # Create main module with enhanced structure
        main_module = ModuleSpec(
            name="main",
            docstring="Main application module"
        )
        
        # Add necessary imports based on application type
        main_module.imports = self._determine_application_imports(requirement)
        
        # Add main function with proper structure
        main_function = FunctionSpec(
            name="main",
            docstring="Main application entry point"
        )
        main_module.functions.append(main_function)
        
        # Add application configuration function if needed
        if self._needs_configuration(requirement):
            config_function = FunctionSpec(
                name="setup_configuration",
                docstring="Set up application configuration"
            )
            main_module.functions.append(config_function)
        
        # Analyze entities for additional modules/classes
        class_entities = [e for e in requirement.entities if e.entity_type in ['class', 'class_name']]
        function_entities = [e for e in requirement.entities if e.entity_type in ['function', 'function_name']]
        
        # Create application-specific classes
        for entity in class_entities:
            class_spec = self._create_class_spec_from_entity(entity)
            structure.classes.append(class_spec)
        
        # Create application-specific functions
        for entity in function_entities:
            func_spec = self._create_function_spec_from_entity(entity)
            structure.functions.append(func_spec)
        
        # Add if __name__ == "__main__" guard
        main_guard = FunctionSpec(
            name="__main_guard__",  # Special marker for main guard
            docstring="Main execution guard"
        )
        main_module.functions.append(main_guard)
        
        structure.modules.append(main_module)
        return structure
    
    def _analyze_basic_dependencies(self, requirement: CodeRequirement, 
                                  structure: CodeStructure) -> List[Dependency]:
        """Analyze basic dependencies from requirements and structure."""
        dependencies = []
        
        # Check for common patterns in description
        description_lower = requirement.description.lower()
        
        # Common standard library dependencies
        if any(keyword in description_lower for keyword in ['json', 'parse json', 'json data']):
            dependencies.append(Dependency(name="json", is_standard_library=True))
        
        if any(keyword in description_lower for keyword in ['regex', 'regular expression', 'pattern']):
            dependencies.append(Dependency(name="re", is_standard_library=True))
        
        if any(keyword in description_lower for keyword in ['datetime', 'date', 'time']):
            dependencies.append(Dependency(name="datetime", is_standard_library=True))
        
        if any(keyword in description_lower for keyword in ['file', 'path', 'directory']):
            dependencies.append(Dependency(name="os", is_standard_library=True))
            dependencies.append(Dependency(name="pathlib", is_standard_library=True))
        
        if any(keyword in description_lower for keyword in ['http', 'request', 'api']):
            dependencies.append(Dependency(name="urllib", is_standard_library=True))
        
        return dependencies
    
    def _calculate_complexity(self, structure: CodeStructure) -> float:
        """Calculate estimated complexity of the structure."""
        complexity = 0.0
        
        # Add complexity for modules
        complexity += len(structure.modules) * self._complexity_weights[CodeType.MODULE]
        
        # Add complexity for classes
        for class_spec in structure.classes:
            complexity += self._complexity_weights[CodeType.CLASS]
            complexity += len(class_spec.methods) * 0.5  # Methods add to complexity
            complexity += len(class_spec.attributes) * 0.2  # Attributes add less
        
        # Add complexity for functions
        complexity += len(structure.functions) * self._complexity_weights[CodeType.FUNCTION]
        
        # Add complexity for dependencies
        complexity += len(structure.dependencies) * 0.3
        
        return complexity
    
    def _identify_design_patterns(self, structure: CodeStructure) -> List[str]:
        """Identify applicable design patterns from structure."""
        patterns = []
        
        # Check for singleton pattern
        for class_spec in structure.classes:
            if any(keyword in class_spec.name.lower() 
                   for keyword in self._design_patterns['singleton']):
                patterns.append('singleton')
        
        # Check for factory pattern
        for func_spec in structure.functions:
            if any(keyword in func_spec.name.lower() 
                   for keyword in self._design_patterns['factory']):
                patterns.append('factory')
        
        # Check for observer pattern
        for class_spec in structure.classes:
            method_names = [method.name.lower() for method in class_spec.methods]
            if any(keyword in ' '.join(method_names) 
                   for keyword in self._design_patterns['observer']):
                patterns.append('observer')
        
        return list(set(patterns))  # Remove duplicates
    
    def _create_implementation_steps(self, structure: CodeStructure) -> List[str]:
        """Create implementation steps for the structure."""
        steps = []
        
        # Step 1: Create basic structure
        steps.append("Create basic project structure and imports")
        
        # Step 2: Implement data models/classes
        if structure.classes:
            steps.append("Implement core classes and their attributes")
            steps.append("Add class methods and business logic")
        
        # Step 3: Implement functions
        if structure.functions:
            steps.append("Implement standalone functions")
        
        # Step 4: Create modules
        if structure.modules:
            steps.append("Organize code into modules")
            steps.append("Set up module imports and exports")
        
        # Step 5: Add error handling
        steps.append("Add error handling and validation")
        
        # Step 6: Create tests
        steps.append("Generate unit tests for all components")
        
        # Step 7: Documentation
        steps.append("Add comprehensive documentation")
        
        return steps
    
    def _extract_function_name(self, description: str) -> str:
        """Extract a function name from description."""
        # Look for explicit function names first
        explicit_patterns = [
            r'function\s+called\s+(\w+)',
            r'called\s+(\w+)\s+that',
            r'called\s+(\w+)\s+which',
            r'function\s+named\s+(\w+)',
            r'named\s+(\w+)\s+that',
            r'named\s+(\w+)\s+which'
        ]
        
        for pattern in explicit_patterns:
            match = re.search(pattern, description.lower())
            if match:
                return match.group(1)
        
        # Look for function-like patterns
        patterns = [
            r'create\s+(?:a\s+)?function\s+(?:called\s+)?(\w+)',
            r'create\s+(?:a\s+)?(\w+(?:\s+\w+)*)\s+function',
            r'generate\s+(?:a\s+)?(\w+(?:\s+\w+)*)',
            r'calculate\s+(?:a\s+)?(\w+(?:\s+\w+)*)',
            r'process\s+(?:a\s+)?(\w+(?:\s+\w+)*)',
            r'handle\s+(?:a\s+)?(\w+(?:\s+\w+)*)',
            r'(\w+(?:\s+\w+)*)\s+function'
        ]
        
        for pattern in patterns:
            match = re.search(pattern, description.lower())
            if match:
                name_part = match.group(1).strip()
                # Remove common words and clean up
                words = name_part.split()
                clean_words = [word for word in words if word not in ['a', 'an', 'the', 'function']]
                if clean_words:
                    return '_'.join(clean_words)
        
        # Try to extract meaningful words
        words = re.findall(r'\b\w+\b', description.lower())
        meaningful_words = [word for word in words if len(word) > 2 and 
                           word not in ['the', 'and', 'for', 'with', 'that', 'this', 'create', 'simple', 'function', 'called']]
        
        if meaningful_words:
            return f"{'_'.join(meaningful_words[:2])}"
        
        # Default function name
        return "generated_function"
    
    def _extract_class_name(self, description: str) -> str:
        """Extract a class name from description."""
        # Look for explicit class names first
        explicit_patterns = [
            r'class\s+called\s+(\w+)',
            r'called\s+(\w+)\s+with',
            r'called\s+(\w+)\s+that',
            r'class\s+named\s+(\w+)',
            r'named\s+(\w+)\s+with',
            r'named\s+(\w+)\s+that'
        ]
        
        for pattern in explicit_patterns:
            match = re.search(pattern, description.lower())
            if match:
                name = match.group(1)
                return name.capitalize()
        
        # Look for class-like patterns
        patterns = [
            r'create\s+(?:a\s+)?class\s+(?:called\s+)?(\w+)',
            r'create\s+(?:a\s+)?(\w+)\s+class',
            r'(\w+)\s+class',
            r'create\s+(?:a\s+)?(\w+)',
            r'(\w+)\s+object',
            r'(\w+)\s+model'
        ]
        
        for pattern in patterns:
            match = re.search(pattern, description.lower())
            if match:
                name = match.group(1).replace(' ', '_')
                return ''.join(word.capitalize() for word in name.split('_'))
        
        # Default class name
        return "GeneratedClass"
    
    def _extract_module_name(self, description: str) -> str:
        """Extract a module name from description."""
        # Look for module-like patterns
        patterns = [
            r'(\w+) module',
            r'create (\w+)',
            r'(\w+) package'
        ]
        
        for pattern in patterns:
            match = re.search(pattern, description.lower())
            if match:
                return match.group(1).replace(' ', '_').lower()
        
        # Default module name
        return "generated_module"
    
    def _create_function_spec_from_entity(self, entity: Entity) -> FunctionSpec:
        """Create a FunctionSpec from an Entity."""
        func_spec = FunctionSpec(
            name=entity.name,
            docstring=f"Function for {entity.name}"
        )
        
        # Extract parameters if available
        if 'parameters' in entity.attributes:
            for param_info in entity.attributes['parameters']:
                param = Parameter(
                    name=param_info.get('name', 'param'),
                    description=param_info.get('description', '')
                )
                func_spec.parameters.append(param)
        
        return func_spec
    
    def _create_class_spec_from_entity(self, entity: Entity) -> ClassSpec:
        """Create a ClassSpec from an Entity."""
        class_spec = ClassSpec(
            name=entity.name,
            docstring=f"Class for {entity.name}"
        )
        
        # Extract methods if available
        if 'methods' in entity.attributes:
            for method_info in entity.attributes['methods']:
                method = FunctionSpec(
                    name=method_info.get('name', 'method'),
                    docstring=method_info.get('description', '')
                )
                class_spec.methods.append(method)
        
        # Extract attributes if available
        if 'attributes' in entity.attributes:
            for attr_info in entity.attributes['attributes']:
                attr = Attribute(
                    name=attr_info.get('name', 'attr'),
                    description=attr_info.get('description', '')
                )
                class_spec.attributes.append(attr)
        
        return class_spec
    
    def _determine_application_imports(self, requirement: CodeRequirement) -> List[Import]:
        """Determine necessary imports for the application."""
        imports = []
        description_lower = requirement.description.lower()
        
        # Common application imports based on description
        if any(keyword in description_lower for keyword in ['web', 'http', 'url', 'scraper', 'request']):
            imports.append(Import(module="requests", is_from_import=False))
            imports.append(Import(module="urllib.parse", is_from_import=False))
        
        if any(keyword in description_lower for keyword in ['json', 'api', 'data']):
            imports.append(Import(module="json", is_from_import=False))
        
        if any(keyword in description_lower for keyword in ['file', 'csv', 'excel', 'data']):
            imports.append(Import(module="os", is_from_import=False))
            imports.append(Import(module="pathlib", is_from_import=False))
        
        if any(keyword in description_lower for keyword in ['log', 'logging', 'debug']):
            imports.append(Import(module="logging", is_from_import=False))
        
        if any(keyword in description_lower for keyword in ['config', 'settings', 'environment']):
            imports.append(Import(module="os", is_from_import=False))
            imports.append(Import(module="configparser", is_from_import=False))
        
        if any(keyword in description_lower for keyword in ['cli', 'command', 'argument', 'parser']):
            imports.append(Import(module="argparse", is_from_import=False))
        
        if any(keyword in description_lower for keyword in ['time', 'schedule', 'delay']):
            imports.append(Import(module="time", is_from_import=False))
        
        # Always add sys for application-level functionality
        imports.append(Import(module="sys", is_from_import=False))
        
        return imports
    
    def _needs_configuration(self, requirement: CodeRequirement) -> bool:
        """Check if the application needs configuration setup."""
        description_lower = requirement.description.lower()
        return any(keyword in description_lower for keyword in [
            'config', 'settings', 'environment', 'setup', 'initialize',
            'database', 'api', 'server', 'client'
        ])