"""
Unit tests for the CodeStructureAnalyzer class.

Tests the core functionality of analyzing requirements and determining
optimal code structure for generation.
"""

import unittest
from python_code_agent.analyzer.code_structure_analyzer import CodeStructureAnalyzer
from python_code_agent.models import (
    CodeRequirement, CodeType, Entity, Constraint, Parameter,
    FunctionSpec, ClassSpec, ModuleSpec, Dependency
)


class TestCodeStructureAnalyzer(unittest.TestCase):
    """Test cases for CodeStructureAnalyzer."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.analyzer = CodeStructureAnalyzer()
    
    def test_init(self):
        """Test analyzer initialization."""
        self.assertIsInstance(self.analyzer, CodeStructureAnalyzer)
        self.assertIsInstance(self.analyzer._design_patterns, dict)
        self.assertIsInstance(self.analyzer._complexity_weights, dict)
    
    def test_analyze_structure_function(self):
        """Test analyzing structure for function requirements."""
        # Create a function requirement
        entity = Entity(
            name="calculate_sum",
            entity_type="function",
            attributes={
                "parameters": [
                    {"name": "a", "description": "First number"},
                    {"name": "b", "description": "Second number"}
                ]
            }
        )
        
        requirement = CodeRequirement(
            description="Create a function to calculate sum of two numbers",
            code_type=CodeType.FUNCTION,
            entities=[entity]
        )
        
        structure = self.analyzer.analyze_structure(requirement)
        
        # Verify structure
        self.assertEqual(len(structure.functions), 1)
        self.assertEqual(structure.functions[0].name, "calculate_sum")
        self.assertEqual(len(structure.functions[0].parameters), 2)
        self.assertIsNotNone(structure.implementation_plan)
    
    def test_analyze_structure_class(self):
        """Test analyzing structure for class requirements."""
        # Create a class requirement
        entity = Entity(
            name="Calculator",
            entity_type="class",
            attributes={
                "methods": [
                    {"name": "add", "description": "Add two numbers"},
                    {"name": "subtract", "description": "Subtract two numbers"}
                ],
                "attributes": [
                    {"name": "precision", "description": "Calculation precision"}
                ]
            }
        )
        
        requirement = CodeRequirement(
            description="Create a Calculator class with basic operations",
            code_type=CodeType.CLASS,
            entities=[entity]
        )
        
        structure = self.analyzer.analyze_structure(requirement)
        
        # Verify structure
        self.assertEqual(len(structure.classes), 1)
        self.assertEqual(structure.classes[0].name, "Calculator")
        self.assertEqual(len(structure.classes[0].methods), 2)
        self.assertEqual(len(structure.classes[0].attributes), 1)
        self.assertIsNotNone(structure.implementation_plan)
    
    def test_analyze_structure_module(self):
        """Test analyzing structure for module requirements."""
        # Create entities for module
        func_entity = Entity(
            name="helper_function",
            entity_type="function"
        )
        
        class_entity = Entity(
            name="HelperClass",
            entity_type="class"
        )
        
        requirement = CodeRequirement(
            description="Create a utility module with helper functions and classes",
            code_type=CodeType.MODULE,
            entities=[func_entity, class_entity]
        )
        
        structure = self.analyzer.analyze_structure(requirement)
        
        # Verify structure
        self.assertEqual(len(structure.modules), 1)
        self.assertEqual(len(structure.modules[0].functions), 1)
        self.assertEqual(len(structure.modules[0].classes), 1)
        self.assertIsNotNone(structure.implementation_plan)
    
    def test_analyze_structure_application(self):
        """Test analyzing structure for application requirements."""
        requirement = CodeRequirement(
            description="Create a simple command-line application",
            code_type=CodeType.APPLICATION,
            entities=[]
        )
        
        structure = self.analyzer.analyze_structure(requirement)
        
        # Verify structure
        self.assertEqual(len(structure.modules), 1)
        self.assertEqual(structure.modules[0].name, "main")
        self.assertEqual(len(structure.modules[0].functions), 1)
        self.assertEqual(structure.modules[0].functions[0].name, "main")
        self.assertIsNotNone(structure.implementation_plan)
    
    def test_analyze_basic_dependencies(self):
        """Test basic dependency analysis."""
        requirement = CodeRequirement(
            description="Create a function that processes JSON data and handles datetime",
            code_type=CodeType.FUNCTION,
            entities=[]
        )
        
        structure = self.analyzer.analyze_structure(requirement)
        
        # Check for expected dependencies
        dep_names = [dep.name for dep in structure.dependencies]
        self.assertIn("json", dep_names)
        self.assertIn("datetime", dep_names)
        
        # Verify they are marked as standard library
        for dep in structure.dependencies:
            if dep.name in ["json", "datetime"]:
                self.assertTrue(dep.is_standard_library)
    
    def test_plan_implementation(self):
        """Test implementation planning."""
        # Create a simple structure
        structure = self.analyzer.analyze_structure(CodeRequirement(
            description="Create a simple function",
            code_type=CodeType.FUNCTION,
            entities=[]
        ))
        
        plan = self.analyzer.plan_implementation(structure)
        
        # Verify plan properties
        self.assertGreater(plan.estimated_complexity, 0)
        self.assertIsInstance(plan.design_patterns, list)
        self.assertIsInstance(plan.steps, list)
        self.assertGreater(len(plan.steps), 0)
        self.assertIsInstance(plan.dependencies, list)
    
    def test_calculate_complexity(self):
        """Test complexity calculation."""
        # Create structure with known complexity
        structure = self.analyzer.analyze_structure(CodeRequirement(
            description="Create a class with methods",
            code_type=CodeType.CLASS,
            entities=[Entity(
                name="TestClass",
                entity_type="class",
                attributes={
                    "methods": [{"name": "method1"}, {"name": "method2"}],
                    "attributes": [{"name": "attr1"}]
                }
            )]
        ))
        
        complexity = self.analyzer._calculate_complexity(structure)
        
        # Should have complexity > 0
        self.assertGreater(complexity, 0)
        
        # Class should contribute more than just functions
        self.assertGreaterEqual(complexity, 2.0)  # Base class complexity
    
    def test_identify_design_patterns(self):
        """Test design pattern identification."""
        # Create structure that should trigger singleton pattern
        structure = self.analyzer.analyze_structure(CodeRequirement(
            description="Create a manager class",
            code_type=CodeType.CLASS,
            entities=[Entity(
                name="DatabaseManager",
                entity_type="class"
            )]
        ))
        
        patterns = self.analyzer._identify_design_patterns(structure)
        
        # Should identify singleton pattern
        self.assertIn("singleton", patterns)
    
    def test_extract_function_name(self):
        """Test function name extraction."""
        test_cases = [
            ("create user account", "user"),
            ("calculate total price", "total"),
            ("process payment function", "payment"),
            ("handle error cases", "error")
        ]
        
        for description, expected_part in test_cases:
            name = self.analyzer._extract_function_name(description)
            self.assertIn(expected_part, name.lower())
    
    def test_extract_class_name(self):
        """Test class name extraction."""
        test_cases = [
            ("User class for authentication", "User"),
            ("create Payment model", "Payment"),
            ("Database object for storage", "Database")
        ]
        
        for description, expected_part in test_cases:
            name = self.analyzer._extract_class_name(description)
            self.assertIn(expected_part, name)
    
    def test_extract_module_name(self):
        """Test module name extraction."""
        test_cases = [
            ("authentication module", "authentication"),
            ("create utils package", "utils"),
            ("database module for storage", "database")
        ]
        
        for description, expected_part in test_cases:
            name = self.analyzer._extract_module_name(description)
            self.assertIn(expected_part, name.lower())
    
    def test_async_function_detection(self):
        """Test detection of async functions."""
        requirement = CodeRequirement(
            description="Create an async function to fetch data",
            code_type=CodeType.FUNCTION,
            entities=[Entity(name="fetch_data", entity_type="function")]
        )
        
        structure = self.analyzer.analyze_structure(requirement)
        
        # Should detect async pattern
        self.assertTrue(structure.functions[0].is_async)
    
    def test_empty_entities_handling(self):
        """Test handling of requirements with no entities."""
        requirement = CodeRequirement(
            description="Create a simple calculator function",
            code_type=CodeType.FUNCTION,
            entities=[]
        )
        
        structure = self.analyzer.analyze_structure(requirement)
        
        # Should still create a function
        self.assertEqual(len(structure.functions), 1)
        # Should contain meaningful words from description
        func_name = structure.functions[0].name.lower()
        self.assertTrue(
            "calculator" in func_name or "simple" in func_name or "function" in func_name,
            f"Function name '{func_name}' should contain meaningful words from description"
        )
    
    def test_determine_dependencies_basic(self):
        """Test basic dependency determination."""
        structure = self.analyzer.analyze_structure(CodeRequirement(
            description="Simple function",
            code_type=CodeType.FUNCTION,
            entities=[]
        ))
        
        dependencies = self.analyzer.determine_dependencies(structure)
        
        # Should return the dependencies from structure
        self.assertEqual(dependencies, structure.dependencies)
    
    def test_enhanced_dependency_resolution(self):
        """Test enhanced dependency resolution with DependencyResolver."""
        # Create a requirement that should trigger multiple dependencies
        requirement = CodeRequirement(
            description="Create a function that fetches JSON data from an API and processes datetime",
            code_type=CodeType.FUNCTION,
            entities=[Entity(
                name="fetch_and_process_data",
                entity_type="function"
            )]
        )
        
        structure = self.analyzer.analyze_structure(requirement)
        
        # Should have inferred dependencies
        dep_names = [dep.name for dep in structure.dependencies]
        
        # Should include basic dependencies from description
        self.assertIn("json", dep_names)
        self.assertIn("datetime", dep_names)
        
        # Should include inferred dependencies from function name
        resolved_deps = self.analyzer.determine_dependencies(structure)
        resolved_names = [dep.name for dep in resolved_deps]
        
        # Should have additional inferred dependencies
        self.assertIn("requests", resolved_names)  # inferred from 'fetch' in function name
        
        # Verify standard library identification
        for dep in resolved_deps:
            if dep.name in ["json", "datetime"]:
                self.assertTrue(dep.is_standard_library)
            elif dep.name == "requests":
                self.assertFalse(dep.is_standard_library)


if __name__ == '__main__':
    unittest.main()