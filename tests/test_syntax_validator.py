"""
Unit tests for the SyntaxValidator class.

Tests the syntax validation functionality including AST parsing,
error detection, and code structure verification.
"""

import unittest
import python_code_agent.models
from python_code_agent.validator.syntax_validator import SyntaxValidator
from python_code_agent.models import ValidationResult, Warning, Suggestion
from python_code_agent.exceptions import ValidationError


class TestSyntaxValidator(unittest.TestCase):
    """Test cases for SyntaxValidator class."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.validator = SyntaxValidator()
    
    def test_init(self):
        """Test SyntaxValidator initialization."""
        validator = SyntaxValidator()
        self.assertIsInstance(validator, SyntaxValidator)
        self.assertIsInstance(validator._builtin_modules, set)
        self.assertIsInstance(validator._standard_library_modules, set)
    
    def test_validate_syntax_valid_code(self):
        """Test validation of syntactically correct code."""
        valid_code = '''
def hello_world():
    """A simple hello world function."""
    return "Hello, World!"

class TestClass:
    """A simple test class."""
    
    def __init__(self):
        self.value = 42
    
    def get_value(self):
        """Get the stored value."""
        return self.value
'''
        
        result = self.validator.validate_syntax(valid_code)
        
        self.assertIsInstance(result, ValidationResult)
        self.assertTrue(result.is_valid)
        self.assertEqual(len(result.syntax_errors), 0)
        self.assertGreaterEqual(result.performance_score, 0.0)
        self.assertLessEqual(result.performance_score, 1.0)
        self.assertGreaterEqual(result.maintainability_score, 0.0)
        self.assertLessEqual(result.maintainability_score, 1.0)
    
    def test_validate_syntax_invalid_code(self):
        """Test validation of syntactically incorrect code."""
        invalid_code = '''
def broken_function(
    """Missing closing parenthesis."""
    return "This won't work"
'''
        
        result = self.validator.validate_syntax(invalid_code)
        
        self.assertIsInstance(result, ValidationResult)
        self.assertFalse(result.is_valid)
        self.assertGreater(len(result.syntax_errors), 0)
        self.assertEqual(result.performance_score, 0.0)
        self.assertEqual(result.maintainability_score, 0.0)
        
        # Check that we have a syntax error
        syntax_error = result.syntax_errors[0]
        self.assertIsInstance(syntax_error, python_code_agent.models.SyntaxError)
        self.assertGreater(syntax_error.line_number, 0)
        self.assertIsInstance(syntax_error.message, str)
    
    def test_validate_syntax_empty_functions_warning(self):
        """Test that empty functions generate warnings."""
        code_with_empty_function = '''
def empty_function():
    pass

class EmptyClass:
    pass
'''
        
        result = self.validator.validate_syntax(code_with_empty_function)
        
        self.assertTrue(result.is_valid)
        self.assertGreater(len(result.warnings), 0)
        
        # Check for empty function warning
        function_warning = next(
            (w for w in result.warnings if w.warning_type == "empty_function"), 
            None
        )
        self.assertIsNotNone(function_warning)
        self.assertIn("empty_function", function_warning.message)
        
        # Check for empty class warning
        class_warning = next(
            (w for w in result.warnings if w.warning_type == "empty_class"), 
            None
        )
        self.assertIsNotNone(class_warning)
        self.assertIn("EmptyClass", class_warning.message)
    
    def test_validate_syntax_missing_docstring_suggestions(self):
        """Test that missing docstrings generate suggestions."""
        code_without_docstrings = '''
def function_without_docstring():
    return "No docstring here"

class ClassWithoutDocstring:
    def method_without_docstring(self):
        return "Also no docstring"
'''
        
        result = self.validator.validate_syntax(code_without_docstrings)
        
        self.assertTrue(result.is_valid)
        self.assertGreater(len(result.suggestions), 0)
        
        # Check for docstring suggestions
        docstring_suggestions = [
            s for s in result.suggestions 
            if s.suggestion_type == "documentation"
        ]
        self.assertGreaterEqual(len(docstring_suggestions), 3)  # function, class, method
    
    def test_validate_syntax_long_lines_suggestions(self):
        """Test that long lines generate style suggestions."""
        code_with_long_lines = '''
def function_with_very_long_line():
    very_long_variable_name = "This is a very long string that exceeds the PEP 8 recommendation of 79 characters per line"
    return very_long_variable_name
'''
        
        result = self.validator.validate_syntax(code_with_long_lines)
        
        self.assertTrue(result.is_valid)
        
        # Check for long line suggestions
        style_suggestions = [
            s for s in result.suggestions 
            if s.suggestion_type == "style"
        ]
        self.assertGreater(len(style_suggestions), 0)
        self.assertIn("79 characters", style_suggestions[0].message)
    
    def test_verify_structure_valid_code(self):
        """Test structure verification with valid code."""
        valid_code = '''
def test_function():
    if True:
        return "valid"
    else:
        return "also valid"
'''
        
        result = self.validator.verify_structure(valid_code)
        self.assertTrue(result)
    
    def test_verify_structure_invalid_syntax(self):
        """Test structure verification with invalid syntax."""
        invalid_code = '''
def broken_function(
    return "missing parenthesis"
'''
        
        result = self.validator.verify_structure(invalid_code)
        self.assertFalse(result)
    
    def test_verify_structure_unbalanced_brackets(self):
        """Test structure verification with unbalanced brackets."""
        unbalanced_code = '''
def function_with_unbalanced_brackets():
    my_list = [1, 2, 3
    return my_list
'''
        
        result = self.validator.verify_structure(unbalanced_code)
        self.assertFalse(result)
    
    def test_check_balanced_brackets_valid(self):
        """Test balanced bracket checking with valid brackets."""
        valid_brackets = 'def func(): return [1, 2, {"key": "value"}]'
        result = self.validator._check_balanced_brackets(valid_brackets)
        self.assertTrue(result)
    
    def test_check_balanced_brackets_invalid(self):
        """Test balanced bracket checking with invalid brackets."""
        invalid_brackets = 'def func(): return [1, 2, {"key": "value"}'
        result = self.validator._check_balanced_brackets(invalid_brackets)
        self.assertFalse(result)
    
    def test_check_balanced_brackets_in_strings(self):
        """Test that brackets in strings don't affect balance checking."""
        code_with_brackets_in_strings = '''
def func():
    message = "This string contains [brackets] and {braces}"
    return message
'''
        result = self.validator._check_balanced_brackets(code_with_brackets_in_strings)
        self.assertTrue(result)
    
    def test_check_indentation_consistency_spaces(self):
        """Test indentation consistency with spaces."""
        space_indented_lines = [
            'def function():',
            '    if True:',
            '        return "consistent spaces"',
            '    else:',
            '        return "also consistent"'
        ]
        
        result = self.validator._check_indentation_consistency(space_indented_lines)
        self.assertTrue(result)
    
    def test_check_indentation_consistency_tabs(self):
        """Test indentation consistency with tabs."""
        tab_indented_lines = [
            'def function():',
            '\tif True:',
            '\t\treturn "consistent tabs"',
            '\telse:',
            '\t\treturn "also consistent"'
        ]
        
        result = self.validator._check_indentation_consistency(tab_indented_lines)
        self.assertTrue(result)
    
    def test_check_indentation_consistency_mixed(self):
        """Test indentation consistency with mixed tabs and spaces."""
        mixed_indented_lines = [
            'def function():',
            '    if True:',  # spaces
            '\t\treturn "mixed indentation"',  # tabs
            '    else:',  # spaces
            '\t\treturn "inconsistent"'  # tabs
        ]
        
        result = self.validator._check_indentation_consistency(mixed_indented_lines)
        self.assertFalse(result)
    
    def test_calculate_performance_score_simple(self):
        """Test performance score calculation for simple code."""
        import ast
        simple_code = '''
def simple_function():
    return "simple"
'''
        tree = ast.parse(simple_code)
        score = self.validator._calculate_performance_score(tree)
        
        self.assertGreaterEqual(score, 0.0)
        self.assertLessEqual(score, 1.0)
        self.assertEqual(score, 1.0)  # Simple code should get perfect score
    
    def test_calculate_performance_score_nested_loops(self):
        """Test performance score calculation for code with nested loops."""
        import ast
        nested_loop_code = '''
def nested_loops():
    for i in range(10):
        for j in range(10):
            print(i, j)
'''
        tree = ast.parse(nested_loop_code)
        score = self.validator._calculate_performance_score(tree)
        
        self.assertGreaterEqual(score, 0.0)
        self.assertLessEqual(score, 1.0)
        self.assertLess(score, 1.0)  # Nested loops should reduce score
    
    def test_calculate_maintainability_score_with_docstrings(self):
        """Test maintainability score calculation with docstrings."""
        import ast
        documented_code = '''
def documented_function():
    """This function has a docstring."""
    return "documented"

def undocumented_function():
    return "undocumented"
'''
        tree = ast.parse(documented_code)
        score = self.validator._calculate_maintainability_score(tree, documented_code)
        
        self.assertGreaterEqual(score, 0.0)
        self.assertLessEqual(score, 1.0)
        self.assertGreater(score, 0.5)  # Should be above 0.5 due to partial documentation
    
    def test_validation_error_handling(self):
        """Test that validation errors are properly handled."""
        # This test ensures that unexpected errors during validation
        # are caught and re-raised as ValidationError
        
        # We'll test with None input to trigger an exception
        with self.assertRaises(ValidationError) as context:
            self.validator.validate_syntax(None)
        
        self.assertIn("Validation process failed", str(context.exception))
        self.assertEqual(context.exception.validation_type, "syntax_validation")
    
    def test_get_standard_library_modules(self):
        """Test that standard library modules are properly identified."""
        std_modules = self.validator._get_standard_library_modules()
        
        self.assertIsInstance(std_modules, set)
        self.assertIn('os', std_modules)
        self.assertIn('sys', std_modules)
        self.assertIn('json', std_modules)
        self.assertIn('datetime', std_modules)
        self.assertGreater(len(std_modules), 10)  # Should have many modules
    
    def test_check_imports_valid_standard_library(self):
        """Test import checking with valid standard library imports."""
        code_with_std_imports = '''
import os
import sys
from json import loads, dumps
from datetime import datetime
'''
        
        issues = self.validator.check_imports(code_with_std_imports)
        
        # Standard library imports should not generate issues
        self.assertEqual(len(issues), 0)
    
    def test_check_imports_missing_module(self):
        """Test import checking with missing/unavailable modules."""
        code_with_missing_import = '''
import nonexistent_module_12345
from another_missing_module import something
'''
        
        issues = self.validator.check_imports(code_with_missing_import)
        
        # Should detect missing modules
        self.assertGreater(len(issues), 0)
        self.assertTrue(any("not found" in issue for issue in issues))
    
    def test_check_imports_syntax_error(self):
        """Test import checking with code that has syntax errors."""
        invalid_code = '''
import os
def broken_function(
    return "syntax error"
'''
        
        issues = self.validator.check_imports(invalid_code)
        
        # Should report that imports can't be checked due to syntax errors
        self.assertGreater(len(issues), 0)
        self.assertTrue(any("syntax errors" in issue for issue in issues))
    
    def test_check_imports_wildcard_import(self):
        """Test detection of wildcard imports."""
        code_with_wildcard = '''
from os import *
import sys
'''
        
        issues = self.validator.check_imports(code_with_wildcard)
        
        # Should detect wildcard import issue
        self.assertGreater(len(issues), 0)
        self.assertTrue(any("Wildcard import" in issue for issue in issues))
    
    def test_check_imports_multiple_imports_per_line(self):
        """Test detection of multiple imports on one line."""
        code_with_multiple_imports = '''
import os, sys, json
from datetime import datetime, timedelta
'''
        
        issues = self.validator.check_imports(code_with_multiple_imports)
        
        # Should detect multiple imports on one line
        self.assertGreater(len(issues), 0)
        self.assertTrue(any("Multiple imports" in issue for issue in issues))
    
    def test_extract_imports_basic(self):
        """Test extraction of basic import statements."""
        code = '''
import os
import sys as system
from json import loads
from datetime import datetime as dt
'''
        
        import ast
        tree = ast.parse(code)
        imports = self.validator._extract_imports(tree)
        
        self.assertEqual(len(imports), 4)
        
        # Check import os
        os_import = next(imp for imp in imports if imp['module'] == 'os')
        self.assertEqual(os_import['type'], 'import')
        self.assertIsNone(os_import['alias'])
        self.assertFalse(os_import['is_from_import'])
        
        # Check import sys as system
        sys_import = next(imp for imp in imports if imp['module'] == 'sys')
        self.assertEqual(sys_import['alias'], 'system')
        
        # Check from json import loads
        json_import = next(imp for imp in imports if imp['module'] == 'json')
        self.assertEqual(json_import['type'], 'from_import')
        self.assertEqual(json_import['name'], 'loads')
        self.assertTrue(json_import['is_from_import'])
        
        # Check from datetime import datetime as dt
        dt_import = next(imp for imp in imports if imp.get('name') == 'datetime')
        self.assertEqual(dt_import['alias'], 'dt')
    
    def test_extract_imports_relative(self):
        """Test extraction of relative import statements."""
        code = '''
from . import module
from ..parent import something
from ...grandparent.module import function
'''
        
        import ast
        tree = ast.parse(code)
        imports = self.validator._extract_imports(tree)
        
        self.assertEqual(len(imports), 3)
        
        # Check relative import levels
        relative_imports = [imp for imp in imports if imp['level'] > 0]
        self.assertEqual(len(relative_imports), 3)
        
        levels = [imp['level'] for imp in relative_imports]
        self.assertIn(1, levels)  # from .
        self.assertIn(2, levels)  # from ..
        self.assertIn(3, levels)  # from ...
    
    def test_check_import_availability_standard_library(self):
        """Test import availability checking for standard library modules."""
        imports = [
            {'module': 'os', 'line': 1},
            {'module': 'sys', 'line': 2},
            {'module': 'json', 'line': 3}
        ]
        
        issues = self.validator._check_import_availability(imports)
        
        # Standard library modules should not generate issues
        self.assertEqual(len(issues), 0)
    
    def test_check_import_availability_missing_module(self):
        """Test import availability checking for missing modules."""
        imports = [
            {'module': 'nonexistent_module_xyz', 'line': 1},
            {'module': 'another_missing_module', 'line': 2}
        ]
        
        issues = self.validator._check_import_availability(imports)
        
        # Should detect missing modules
        self.assertEqual(len(issues), 2)
        self.assertTrue(all("not found" in issue for issue in issues))
    
    def test_check_circular_dependencies_basic(self):
        """Test basic circular dependency detection."""
        code = '''
import mymodule

def mymodule():
    return "potential conflict"

class MyClass:
    pass
'''
        
        import ast
        tree = ast.parse(code)
        imports = self.validator._extract_imports(tree)
        issues = self.validator._check_circular_dependencies(imports, code)
        
        # Should detect potential circular dependency
        self.assertGreater(len(issues), 0)
        self.assertTrue(any("circular dependency" in issue.lower() for issue in issues))
    
    def test_check_import_style_wildcard(self):
        """Test import style checking for wildcard imports."""
        imports = [
            {
                'module': 'os',
                'name': '*',
                'line': 1,
                'type': 'from_import',
                'is_from_import': True
            }
        ]
        
        issues = self.validator._check_import_style(imports)
        
        # Should detect wildcard import
        self.assertGreater(len(issues), 0)
        self.assertTrue(any("Wildcard import" in issue for issue in issues))
    
    def test_check_import_style_multiple_per_line(self):
        """Test import style checking for multiple imports per line."""
        imports = [
            {'module': 'os', 'line': 1, 'type': 'import', 'is_from_import': False},
            {'module': 'sys', 'line': 1, 'type': 'import', 'is_from_import': False},
            {'module': 'json', 'line': 1, 'type': 'import', 'is_from_import': False}
        ]
        
        issues = self.validator._check_import_style(imports)
        
        # Should detect multiple imports on one line
        self.assertGreater(len(issues), 0)
        self.assertTrue(any("Multiple imports" in issue for issue in issues))
    
    def test_check_imports_error_handling(self):
        """Test error handling in import checking."""
        # Test with None input to trigger an exception
        with self.assertRaises(ValidationError) as context:
            self.validator.check_imports(None)
        
        self.assertIn("Import checking failed", str(context.exception))
        self.assertEqual(context.exception.validation_type, "import_validation")


if __name__ == '__main__':
    unittest.main()