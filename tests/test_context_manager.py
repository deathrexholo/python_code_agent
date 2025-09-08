"""
Unit tests for the ContextManager class.

Tests the project context analysis, coding style detection,
and existing codebase analysis functionality.
"""

import unittest
import tempfile
import os
import shutil
from pathlib import Path
from unittest.mock import patch, mock_open

from python_code_agent.context.context_manager import ContextManager
from python_code_agent.models import ProjectContext, CodeAnalysis, Dependency
from python_code_agent.exceptions import ContextError


class TestContextManager(unittest.TestCase):
    """Test cases for ContextManager functionality."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.context_manager = ContextManager()
        self.temp_dir = tempfile.mkdtemp()
        
    def tearDown(self):
        """Clean up test fixtures."""
        shutil.rmtree(self.temp_dir, ignore_errors=True)
    
    def test_init(self):
        """Test ContextManager initialization."""
        manager = ContextManager()
        self.assertIsInstance(manager._supported_extensions, set)
        self.assertIn('.py', manager._supported_extensions)
        self.assertIsInstance(manager._ignore_patterns, set)
        self.assertIn('__pycache__', manager._ignore_patterns)
    
    def test_load_project_context_nonexistent_path(self):
        """Test loading context from non-existent path."""
        with self.assertRaises(ContextError) as cm:
            self.context_manager.load_project_context("/nonexistent/path")
        
        self.assertEqual(cm.exception.context_type, "load_project")
        self.assertIn("does not exist", str(cm.exception))
    
    def test_load_project_context_file_not_directory(self):
        """Test loading context from a file instead of directory."""
        # Create a temporary file
        temp_file = os.path.join(self.temp_dir, "test_file.txt")
        with open(temp_file, 'w') as f:
            f.write("test content")
        
        with self.assertRaises(ContextError) as cm:
            self.context_manager.load_project_context(temp_file)
        
        self.assertEqual(cm.exception.context_type, "load_project")
        self.assertIn("not a directory", str(cm.exception))
    
    def test_load_project_context_empty_directory(self):
        """Test loading context from empty directory."""
        context = self.context_manager.load_project_context(self.temp_dir)
        
        self.assertIsInstance(context, ProjectContext)
        self.assertEqual(context.project_path, self.temp_dir)
        self.assertEqual(context.existing_modules, [])
        self.assertIsInstance(context.coding_style, dict)
        self.assertIsInstance(context.dependencies, list)
    
    def test_load_project_context_with_python_files(self):
        """Test loading context from directory with Python files."""
        # Create test Python files
        test_files = {
            "main.py": '''
"""Main module."""
import os
import json
from typing import List

def hello_world(name: str) -> str:
    """Say hello to someone."""
    return f"Hello, {name}!"

class TestClass:
    """A test class."""
    
    def __init__(self, value: int):
        self.value = value
    
    def get_value(self) -> int:
        """Get the value."""
        return self.value
''',
            "utils.py": '''
"""Utility functions."""
import sys
from pathlib import Path

def read_file(path):
    with open(path, 'r') as f:
        return f.read()

def process_data(data):
    if not data:
        raise ValueError("Data cannot be empty")
    return data.upper()
''',
            "subdir/helper.py": '''
"""Helper module."""
import datetime

def get_timestamp():
    return datetime.datetime.now()
'''
        }
        
        # Create directory structure and files
        subdir = os.path.join(self.temp_dir, "subdir")
        os.makedirs(subdir)
        
        for file_path, content in test_files.items():
            full_path = os.path.join(self.temp_dir, file_path)
            with open(full_path, 'w') as f:
                f.write(content)
        
        # Load project context
        context = self.context_manager.load_project_context(self.temp_dir)
        
        # Verify results
        self.assertIsInstance(context, ProjectContext)
        self.assertEqual(context.project_path, self.temp_dir)
        self.assertEqual(len(context.existing_modules), 3)
        self.assertIn("main.py", context.existing_modules)
        self.assertIn("utils.py", context.existing_modules)
        self.assertIn(os.path.join("subdir", "helper.py"), context.existing_modules)
        
        # Check coding style detection
        self.assertIn('indentation', context.coding_style)
        self.assertIn('indent_size', context.coding_style)
        self.assertIn('quote_style', context.coding_style)
        
        # Check dependencies
        self.assertIsInstance(context.dependencies, list)
        dependency_names = [dep.name for dep in context.dependencies]
        self.assertIn('os', dependency_names)
        self.assertIn('json', dependency_names)
        self.assertIn('typing', dependency_names)
    
    def test_find_python_modules(self):
        """Test finding Python modules in project."""
        # Create test structure
        files = [
            "main.py",
            "utils.py",
            "package/__init__.py",
            "package/module.py",
            "tests/test_main.py",
            "__pycache__/main.cpython-39.pyc",  # Should be ignored
            ".git/config",  # Should be ignored
            "README.md"  # Not Python, should be ignored
        ]
        
        for file_path in files:
            full_path = os.path.join(self.temp_dir, file_path)
            os.makedirs(os.path.dirname(full_path), exist_ok=True)
            with open(full_path, 'w') as f:
                f.write("# Test content")
        
        modules = self.context_manager._find_python_modules(self.temp_dir)
        
        expected_modules = [
            "main.py",
            "utils.py", 
            os.path.join("package", "__init__.py"),
            os.path.join("package", "module.py"),
            os.path.join("tests", "test_main.py")
        ]
        
        self.assertEqual(len(modules), 5)
        for expected in expected_modules:
            self.assertIn(expected, modules)
        
        # Verify ignored files are not included
        self.assertNotIn("__pycache__/main.cpython-39.pyc", modules)
        self.assertNotIn(".git/config", modules)
        self.assertNotIn("README.md", modules)
    
    def test_detect_coding_style_spaces(self):
        """Test detecting spaces indentation style."""
        content = '''
def function():
    if True:
        return "hello"
    else:
        return "world"

class MyClass:
    def method(self):
        pass
'''
        
        with patch('builtins.open', mock_open(read_data=content)):
            style = self.context_manager._detect_coding_style(self.temp_dir, ["test.py"])
        
        self.assertEqual(style['indentation'], 'spaces')
        self.assertEqual(style['indent_size'], 4)
    
    def test_detect_coding_style_tabs(self):
        """Test detecting tabs indentation style."""
        content = '''
def function():
\tif True:
\t\treturn "hello"
\telse:
\t\treturn "world"
'''
        
        with patch('builtins.open', mock_open(read_data=content)):
            style = self.context_manager._detect_coding_style(self.temp_dir, ["test.py"])
        
        self.assertEqual(style['indentation'], 'tabs')
        self.assertEqual(style['indent_size'], 1)
    
    def test_detect_coding_style_quotes(self):
        """Test detecting quote style preference."""
        content_single = '''
message = 'Hello world'
name = 'John'
greeting = f'Hi {name}'
'''
        
        content_double = '''
message = "Hello world"
name = "John"
greeting = f"Hi {name}"
'''
        
        with patch('builtins.open', mock_open(read_data=content_single)):
            style = self.context_manager._detect_coding_style(self.temp_dir, ["test.py"])
        self.assertEqual(style['quote_style'], 'single')
        
        with patch('builtins.open', mock_open(read_data=content_double)):
            style = self.context_manager._detect_coding_style(self.temp_dir, ["test.py"])
        self.assertEqual(style['quote_style'], 'double')
    
    def test_extract_dependencies(self):
        """Test extracting dependencies from Python files."""
        content = '''
import os
import sys
import json
from typing import List, Dict
from pathlib import Path
import requests
from custom_module import helper
'''
        
        with patch('builtins.open', mock_open(read_data=content)):
            deps = self.context_manager._extract_dependencies(self.temp_dir, ["test.py"])
        
        dep_names = [dep.name for dep in deps]
        
        # Check standard library modules
        self.assertIn('os', dep_names)
        self.assertIn('sys', dep_names)
        self.assertIn('json', dep_names)
        self.assertIn('typing', dep_names)
        self.assertIn('pathlib', dep_names)
        
        # Check external modules
        self.assertIn('requests', dep_names)
        self.assertIn('custom_module', dep_names)
        
        # Verify standard library detection
        os_dep = next(dep for dep in deps if dep.name == 'os')
        self.assertTrue(os_dep.is_standard_library)
        
        requests_dep = next(dep for dep in deps if dep.name == 'requests')
        self.assertFalse(requests_dep.is_standard_library)
    
    def test_analyze_existing_code(self):
        """Test analyzing existing code patterns."""
        # Create a test context
        context = ProjectContext(
            project_path=self.temp_dir,
            existing_modules=["test.py"],
            coding_style={},
            dependencies=[]
        )
        
        # Create test file content
        content = '''
"""Test module with various patterns."""
import logging
from typing import List
from dataclasses import dataclass

logger = logging.getLogger(__name__)

@dataclass
class Person:
    """A person class."""
    name: str
    age: int
    
    def greet(self) -> str:
        """Greet someone."""
        try:
            return f"Hello, I'm {self.name}"
        except Exception as e:
            logger.error(f"Error in greet: {e}")
            raise

def process_data(data: List[str]) -> List[str]:
    """Process a list of data."""
    if not data:
        raise ValueError("Data cannot be empty")
    
    result = []
    for item in data:
        if item:
            result.append(item.upper())
    return result

async def async_function():
    """An async function."""
    await some_operation()
'''
        
        test_file = os.path.join(self.temp_dir, "test.py")
        with open(test_file, 'w') as f:
            f.write(content)
        
        # Analyze the code
        analysis = self.context_manager.analyze_existing_code(context)
        
        # Verify analysis results
        self.assertIsInstance(analysis, CodeAnalysis)
        self.assertIsInstance(analysis.style_patterns, dict)
        self.assertIsInstance(analysis.naming_conventions, dict)
        self.assertIsInstance(analysis.common_patterns, list)
        self.assertIsInstance(analysis.complexity_metrics, dict)
        
        # Check for detected patterns (some may not be detected due to sampling)
        # At least one pattern should be detected
        self.assertGreater(len(analysis.common_patterns), 0)
        
        # Check style patterns
        self.assertGreater(analysis.style_patterns['docstring_presence'], 0)
        self.assertGreater(analysis.style_patterns['type_hints_usage'], 0)
        # Check that some error handling pattern was detected
        self.assertGreater(len(analysis.style_patterns['error_handling_patterns']), 0)
    
    def test_analyze_naming_conventions(self):
        """Test analyzing naming conventions."""
        context = ProjectContext(
            project_path=self.temp_dir,
            existing_modules=["test.py"],
            coding_style={},
            dependencies=[]
        )
        
        content = '''
class PersonManager:
    def __init__(self):
        self.people_list = []
        self.MAX_PEOPLE = 100
    
    def add_person(self, person_data):
        self.people_list.append(person_data)
    
    def get_person_count(self):
        return len(self.people_list)

def process_user_input(user_input):
    return user_input.strip()

GLOBAL_CONSTANT = "test"
'''
        
        test_file = os.path.join(self.temp_dir, "test.py")
        with open(test_file, 'w') as f:
            f.write(content)
        
        conventions = self.context_manager._analyze_naming_conventions(context)
        
        self.assertEqual(conventions['function_naming'], 'snake_case')
        self.assertEqual(conventions['class_naming'], 'PascalCase')
        self.assertEqual(conventions['variable_naming'], 'snake_case')
    
    def test_calculate_complexity_metrics(self):
        """Test calculating complexity metrics."""
        context = ProjectContext(
            project_path=self.temp_dir,
            existing_modules=["test.py"],
            coding_style={},
            dependencies=[]
        )
        
        content = '''
class Calculator:
    def add(self, a, b):
        return a + b
    
    def complex_method(self, data):
        if not data:
            return None
        
        result = 0
        for item in data:
            if item > 0:
                if item % 2 == 0:
                    result += item * 2
                else:
                    result += item
            else:
                try:
                    result += abs(item)
                except Exception:
                    continue
        
        return result

def simple_function():
    return "hello"

def another_complex_function(x, y):
    if x > y:
        return x
    elif x < y:
        return y
    else:
        return 0
'''
        
        test_file = os.path.join(self.temp_dir, "test.py")
        with open(test_file, 'w') as f:
            f.write(content)
        
        metrics = self.context_manager._calculate_complexity_metrics(context)
        
        self.assertIsInstance(metrics['average_function_length'], float)
        self.assertIsInstance(metrics['average_class_methods'], float)
        self.assertIsInstance(metrics['cyclomatic_complexity'], float)
        self.assertIsInstance(metrics['nesting_depth'], float)
        
        # Complex method should increase average complexity
        self.assertGreater(metrics['cyclomatic_complexity'], 1.0)
        self.assertGreater(metrics['nesting_depth'], 1.0)
    
    def test_calculate_nesting_depth(self):
        """Test calculating nesting depth of AST nodes."""
        import ast
        
        # Simple function with no nesting
        code1 = "def simple(): return 1"
        tree1 = ast.parse(code1)
        func1 = tree1.body[0]
        depth1 = self.context_manager._calculate_nesting_depth(func1)
        self.assertEqual(depth1, 0)
        
        # Function with nested if statements
        code2 = '''
def nested():
    if True:
        if True:
            if True:
                return 1
    return 0
'''
        tree2 = ast.parse(code2)
        func2 = tree2.body[0]
        depth2 = self.context_manager._calculate_nesting_depth(func2)
        self.assertEqual(depth2, 3)
    
    def test_ensure_compatibility_valid_code(self):
        """Test compatibility check with valid, compatible code."""
        context = ProjectContext(
            project_path=self.temp_dir,
            existing_modules=[],
            coding_style={'indentation': 'spaces', 'indent_size': 4, 'quote_style': 'double'},
            dependencies=[]
        )
        
        new_code = '''
def new_function(x: int) -> int:
    """A new function."""
    return x * 2
'''
        
        result = self.context_manager.ensure_compatibility(new_code, context)
        self.assertTrue(result)
    
    def test_ensure_compatibility_syntax_error(self):
        """Test compatibility check with syntax error."""
        context = ProjectContext(
            project_path=self.temp_dir,
            existing_modules=[],
            coding_style={},
            dependencies=[]
        )
        
        new_code = '''
def invalid_function(
    return "missing closing parenthesis"
'''
        
        result = self.context_manager.ensure_compatibility(new_code, context)
        self.assertFalse(result)
    
    def test_ensure_compatibility_naming_conflict(self):
        """Test compatibility check with naming conflicts."""
        # Create existing code with a function
        existing_code = '''
def existing_function():
    return "exists"
'''
        
        test_file = os.path.join(self.temp_dir, "existing.py")
        with open(test_file, 'w') as f:
            f.write(existing_code)
        
        context = ProjectContext(
            project_path=self.temp_dir,
            existing_modules=["existing.py"],
            coding_style={},
            dependencies=[]
        )
        
        # New code with conflicting name
        new_code = '''
def existing_function():
    return "conflict"
'''
        
        result = self.context_manager.ensure_compatibility(new_code, context)
        self.assertFalse(result)
    
    def test_detect_naming_conflicts(self):
        """Test detecting naming conflicts."""
        # Create existing code
        existing_code = '''
class ExistingClass:
    def existing_method(self):
        pass

def existing_function():
    pass

EXISTING_CONSTANT = "value"
'''
        
        test_file = os.path.join(self.temp_dir, "existing.py")
        with open(test_file, 'w') as f:
            f.write(existing_code)
        
        context = ProjectContext(
            project_path=self.temp_dir,
            existing_modules=["existing.py"],
            coding_style={},
            dependencies=[]
        )
        
        # New code with conflicts
        new_code = '''
class ExistingClass:  # Conflict
    pass

def new_function():  # No conflict
    pass

def existing_function():  # Conflict
    pass
'''
        
        conflicts = self.context_manager.detect_naming_conflicts(new_code, context)
        
        self.assertGreater(len(conflicts), 0)
        conflict_names = [conflict.split(': ')[1] for conflict in conflicts]
        self.assertIn('ExistingClass', conflict_names)
        self.assertIn('existing_function', conflict_names)
    
    def test_apply_consistent_style_indentation(self):
        """Test applying consistent indentation style."""
        context = ProjectContext(
            project_path=self.temp_dir,
            existing_modules=[],
            coding_style={'indentation': 'spaces', 'indent_size': 4},
            dependencies=[]
        )
        
        # Code with tab indentation
        new_code = '''
def function():
\tif True:
\t\treturn "hello"
'''
        
        styled_code = self.context_manager.apply_consistent_style(new_code, context)
        
        # Should be converted to spaces
        self.assertNotIn('\t', styled_code)
        self.assertIn('    if True:', styled_code)
        self.assertIn('        return "hello"', styled_code)
    
    def test_apply_consistent_style_quotes(self):
        """Test applying consistent quote style."""
        context = ProjectContext(
            project_path=self.temp_dir,
            existing_modules=[],
            coding_style={'quote_style': 'single'},
            dependencies=[]
        )
        
        new_code = '''
message = "Hello world"
name = "John"
'''
        
        styled_code = self.context_manager.apply_consistent_style(new_code, context)
        
        # Should be converted to single quotes
        self.assertIn("message = 'Hello world'", styled_code)
        self.assertIn("name = 'John'", styled_code)
    
    def test_extract_names_from_code(self):
        """Test extracting names from code."""
        code = '''
class MyClass:
    def method(self):
        pass

def my_function():
    local_var = 10
    return local_var

GLOBAL_CONSTANT = "value"
module_var = 42
'''
        
        names = self.context_manager._extract_names_from_code(code)
        
        self.assertIn('MyClass', names['classes'])
        self.assertIn('my_function', names['functions'])
        self.assertIn('GLOBAL_CONSTANT', names['constants'])
        self.assertIn('module_var', names['variables'])
    
    def test_validate_syntax(self):
        """Test syntax validation."""
        valid_code = "def test(): return 42"
        invalid_code = "def test( return 42"
        
        self.assertTrue(self.context_manager._validate_syntax(valid_code))
        self.assertFalse(self.context_manager._validate_syntax(invalid_code))
    
    def test_check_indentation_consistency(self):
        """Test checking indentation consistency."""
        style_spaces = {'indentation': 'spaces', 'indent_size': 4}
        style_tabs = {'indentation': 'tabs', 'indent_size': 1}
        
        code_spaces = '''
def function():
    if True:
        return "hello"
'''
        
        code_tabs = '''
def function():
\tif True:
\t\treturn "hello"
'''
        
        code_mixed = '''
def function():
    if True:
\t\treturn "hello"
'''
        
        self.assertTrue(self.context_manager._check_indentation_consistency(code_spaces, style_spaces))
        self.assertTrue(self.context_manager._check_indentation_consistency(code_tabs, style_tabs))
        self.assertFalse(self.context_manager._check_indentation_consistency(code_mixed, style_spaces))
        self.assertFalse(self.context_manager._check_indentation_consistency(code_mixed, style_tabs))
    
    def test_check_quote_consistency(self):
        """Test checking quote style consistency."""
        style_single = {'quote_style': 'single'}
        style_double = {'quote_style': 'double'}
        
        code_single = "message = 'Hello world'"
        code_double = 'message = "Hello world"'
        code_mixed_prefer_double = '''message = "Hello"; name = "John"; greeting = 'Hi' '''
        code_mixed_prefer_single = '''message = 'Hello'; name = 'John'; greeting = "Hi" '''
        
        self.assertTrue(self.context_manager._check_quote_consistency(code_single, style_single))
        self.assertTrue(self.context_manager._check_quote_consistency(code_double, style_double))
        
        # Mixed quotes - should pass if majority matches preference
        self.assertTrue(self.context_manager._check_quote_consistency(code_mixed_prefer_double, style_double))
        self.assertTrue(self.context_manager._check_quote_consistency(code_mixed_prefer_single, style_single))
        
        # Mixed quotes - should fail if majority doesn't match preference
        self.assertFalse(self.context_manager._check_quote_consistency(code_mixed_prefer_double, style_single))
        self.assertFalse(self.context_manager._check_quote_consistency(code_mixed_prefer_single, style_double))
    
    def test_check_import_compatibility(self):
        """Test checking import compatibility."""
        context = ProjectContext(
            project_path=self.temp_dir,
            existing_modules=[],
            coding_style={},
            dependencies=[
                Dependency(name='requests', is_standard_library=False),
                Dependency(name='os', is_standard_library=True)
            ]
        )
        
        # Code with compatible imports
        compatible_code = '''
import os
import json
import requests
'''
        
        # Code with new import (should still be compatible)
        new_import_code = '''
import os
import numpy
'''
        
        # Code with syntax error
        invalid_code = '''
import os
import 
'''
        
        self.assertTrue(self.context_manager._check_import_compatibility(compatible_code, context))
        self.assertTrue(self.context_manager._check_import_compatibility(new_import_code, context))
        self.assertFalse(self.context_manager._check_import_compatibility(invalid_code, context))


if __name__ == '__main__':
    unittest.main()