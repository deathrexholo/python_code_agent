"""
Unit tests for the DependencyResolver class.

Tests the functionality of analyzing imports, detecting conflicts,
and resolving dependencies.
"""

import unittest
from python_code_agent.analyzer.dependency_resolver import DependencyResolver
from python_code_agent.models import (
    Dependency, Import, CodeStructure, ModuleSpec, FunctionSpec, ClassSpec
)


class TestDependencyResolver(unittest.TestCase):
    """Test cases for DependencyResolver."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.resolver = DependencyResolver()
    
    def test_init(self):
        """Test resolver initialization."""
        self.assertIsInstance(self.resolver, DependencyResolver)
        self.assertIsInstance(self.resolver._standard_library, set)
        self.assertIsInstance(self.resolver._common_external, set)
        self.assertIsInstance(self.resolver._conflicts, dict)
    
    def test_analyze_imports_simple(self):
        """Test analyzing simple import statements."""
        code = """
import os
import sys
from datetime import datetime
from collections import defaultdict
"""
        
        imports = self.resolver.analyze_imports(code)
        
        # Should find 4 imports
        self.assertEqual(len(imports), 4)
        
        # Check import details
        import_modules = [imp.module for imp in imports]
        self.assertIn('os', import_modules)
        self.assertIn('sys', import_modules)
        self.assertIn('datetime', import_modules)
        self.assertIn('collections', import_modules)
        
        # Check from imports
        datetime_import = next(imp for imp in imports if imp.module == 'datetime')
        self.assertTrue(datetime_import.is_from_import)
        self.assertIn('datetime', datetime_import.items)
    
    def test_analyze_imports_with_aliases(self):
        """Test analyzing imports with aliases."""
        code = """
import numpy as np
from pandas import DataFrame as df
"""
        
        imports = self.resolver.analyze_imports(code)
        
        self.assertEqual(len(imports), 2)
        
        # Check alias
        numpy_import = next(imp for imp in imports if imp.module == 'numpy')
        self.assertEqual(numpy_import.alias, 'np')
    
    def test_analyze_imports_invalid_code(self):
        """Test analyzing invalid Python code."""
        code = "import os\nthis is not valid python"
        
        with self.assertRaises(Exception):
            self.resolver.analyze_imports(code)
    
    def test_identify_dependencies(self):
        """Test converting imports to dependencies."""
        imports = [
            Import(module='os', is_from_import=False),
            Import(module='requests', is_from_import=False),
            Import(module='json', is_from_import=False),
            Import(module='numpy.random', is_from_import=True, items=['randint'])
        ]
        
        dependencies = self.resolver.identify_dependencies(imports)
        
        # Should have 4 unique dependencies
        self.assertEqual(len(dependencies), 4)
        
        # Check standard library identification
        dep_dict = {dep.name: dep for dep in dependencies}
        
        self.assertTrue(dep_dict['os'].is_standard_library)
        self.assertTrue(dep_dict['json'].is_standard_library)
        self.assertFalse(dep_dict['requests'].is_standard_library)
        self.assertFalse(dep_dict['numpy'].is_standard_library)
    
    def test_detect_conflicts(self):
        """Test conflict detection between dependencies."""
        # Create conflicting dependencies
        dependencies = [
            Dependency(name='tensorflow', is_standard_library=False),
            Dependency(name='torch', is_standard_library=False),
            Dependency(name='flask', is_standard_library=False),
            Dependency(name='django', is_standard_library=False)
        ]
        
        conflicts = self.resolver.detect_conflicts(dependencies)
        
        # Should detect conflicts
        self.assertGreater(len(conflicts), 0)
        self.assertTrue(any('TensorFlow and PyTorch' in conflict for conflict in conflicts))
        self.assertTrue(any('Flask and Django' in conflict for conflict in conflicts))
    
    def test_detect_no_conflicts(self):
        """Test no conflicts with compatible dependencies."""
        dependencies = [
            Dependency(name='requests', is_standard_library=False),
            Dependency(name='json', is_standard_library=True),
            Dependency(name='os', is_standard_library=True)
        ]
        
        conflicts = self.resolver.detect_conflicts(dependencies)
        
        # Should have no conflicts
        self.assertEqual(len(conflicts), 0)
    
    def test_generate_import_statements(self):
        """Test generating import statements from dependencies."""
        dependencies = [
            Dependency(name='requests', is_standard_library=False),
            Dependency(name='os', is_standard_library=True),
            Dependency(name='json', is_standard_library=True),
            Dependency(name='numpy', is_standard_library=False)
        ]
        
        statements = self.resolver.generate_import_statements(dependencies)
        
        # Should have imports and blank line
        self.assertGreater(len(statements), 4)
        
        # Standard library should come first
        self.assertTrue(statements[0].startswith('import json') or statements[0].startswith('import os'))
        
        # Should have blank line separating standard and external
        self.assertIn('', statements)
        
        # External libraries should come after blank line
        blank_index = statements.index('')
        external_statements = statements[blank_index + 1:]
        self.assertTrue(any('numpy' in stmt for stmt in external_statements))
        self.assertTrue(any('requests' in stmt for stmt in external_statements))
    
    def test_resolve_dependencies_from_structure(self):
        """Test resolving dependencies from code structure."""
        # Create a structure with modules and functions
        structure = CodeStructure()
        
        # Add a module with imports
        module = ModuleSpec(
            name='test_module',
            imports=[
                Import(module='os', is_from_import=False),
                Import(module='requests', is_from_import=False)
            ]
        )
        structure.modules.append(module)
        
        # Add functions that should infer dependencies
        func = FunctionSpec(name='fetch_json_data')
        structure.functions.append(func)
        
        dependencies = self.resolver.resolve_dependencies(structure)
        
        # Should have dependencies from imports and inferred
        dep_names = [dep.name for dep in dependencies]
        self.assertIn('os', dep_names)
        self.assertIn('requests', dep_names)
        # Should infer json dependency from function name
        self.assertIn('json', dep_names)
    
    def test_is_standard_library(self):
        """Test standard library identification."""
        # Test known standard library modules
        self.assertTrue(self.resolver._is_standard_library('os'))
        self.assertTrue(self.resolver._is_standard_library('sys'))
        self.assertTrue(self.resolver._is_standard_library('json'))
        self.assertTrue(self.resolver._is_standard_library('datetime'))
        
        # Test known external modules
        self.assertFalse(self.resolver._is_standard_library('requests'))
        self.assertFalse(self.resolver._is_standard_library('numpy'))
        self.assertFalse(self.resolver._is_standard_library('pandas'))
    
    def test_infer_dependencies_from_function_names(self):
        """Test inferring dependencies from function names."""
        structure = CodeStructure()
        
        # Add functions with names that should trigger dependency inference
        functions = [
            FunctionSpec(name='fetch_api_data'),
            FunctionSpec(name='parse_json_response'),
            FunctionSpec(name='format_datetime'),
            FunctionSpec(name='read_file_content'),
            FunctionSpec(name='match_regex_pattern')
        ]
        structure.functions.extend(functions)
        
        inferred = self.resolver._infer_dependencies_from_structure(structure)
        
        # Should infer appropriate dependencies
        dep_names = [dep.name for dep in inferred]
        self.assertIn('requests', dep_names)  # from fetch_api_data
        self.assertIn('json', dep_names)      # from parse_json_response
        self.assertIn('datetime', dep_names)  # from format_datetime
        self.assertIn('pathlib', dep_names)   # from read_file_content
        self.assertIn('re', dep_names)        # from match_regex_pattern
    
    def test_duplicate_dependency_handling(self):
        """Test handling of duplicate dependencies."""
        imports = [
            Import(module='os', is_from_import=False),
            Import(module='os.path', is_from_import=True, items=['join']),
            Import(module='requests', is_from_import=False),
            Import(module='requests.auth', is_from_import=True, items=['HTTPBasicAuth'])
        ]
        
        dependencies = self.resolver.identify_dependencies(imports)
        
        # Should not have duplicates for root modules
        dep_names = [dep.name for dep in dependencies]
        self.assertEqual(dep_names.count('os'), 1)
        self.assertEqual(dep_names.count('requests'), 1)


if __name__ == '__main__':
    unittest.main()