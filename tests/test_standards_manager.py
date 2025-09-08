"""
Unit tests for the StandardsManager class.

Tests coding standards application, output preferences, and Python version compatibility.
"""

import unittest
from unittest.mock import patch

from python_code_agent.config.standards_manager import StandardsManager, CodeFormatting
from python_code_agent.models import (
    AgentConfiguration, CodingStandards, OutputPreferences, IntegrationSettings
)
from python_code_agent.exceptions import ConfigurationError


class TestStandardsManager(unittest.TestCase):
    """Test cases for StandardsManager."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.config = AgentConfiguration()
        self.standards_manager = StandardsManager(self.config)
    
    def test_init(self):
        """Test initialization of standards manager."""
        self.assertEqual(self.standards_manager.config, self.config)
        self.assertEqual(self.standards_manager.coding_standards, self.config.coding_standards)
        self.assertEqual(self.standards_manager.output_preferences, self.config.output_preferences)
        self.assertIsInstance(self.standards_manager._python_features, dict)
    
    def test_apply_coding_standards_basic(self):
        """Test basic coding standards application."""
        code = '''def test_function():
    print("hello world")
    return True'''
        
        result = self.standards_manager.apply_coding_standards(code)
        
        self.assertIsInstance(result, CodeFormatting)
        self.assertIsInstance(result.formatted_code, str)
        self.assertIsInstance(result.changes_made, list)
        self.assertIsInstance(result.warnings, list)
    
    def test_apply_line_length_formatting(self):
        """Test line length formatting."""
        self.config.coding_standards.max_line_length = 50
        manager = StandardsManager(self.config)
        
        long_line = "def very_long_function_name_that_exceeds_limit(param1, param2, param3):"
        code = f"{long_line}\n    pass"
        
        result = manager.apply_coding_standards(code)
        
        # Should attempt to break long lines
        self.assertTrue(any("long line" in change for change in result.changes_made))
    
    def test_apply_indentation_spaces(self):
        """Test indentation with spaces."""
        self.config.coding_standards.use_tabs = False
        self.config.coding_standards.indent_size = 2
        manager = StandardsManager(self.config)
        
        code = '''def test():
        print("test")'''
        
        result = manager.apply_coding_standards(code)
        
        # Should fix indentation
        lines = result.formatted_code.split('\n')
        self.assertTrue(lines[1].startswith('  '))  # 2 spaces
    
    def test_apply_indentation_tabs(self):
        """Test indentation with tabs."""
        self.config.coding_standards.use_tabs = True
        manager = StandardsManager(self.config)
        
        code = '''def test():
    print("test")'''
        
        result = manager.apply_coding_standards(code)
        
        # Should convert to tabs
        self.assertTrue(any("indentation" in change for change in result.changes_made))
    
    def test_apply_quote_style_single(self):
        """Test converting to single quotes."""
        self.config.coding_standards.quote_style = "single"
        manager = StandardsManager(self.config)
        
        code = '''print("hello world")'''
        
        result = manager.apply_coding_standards(code)
        
        self.assertIn("'hello world'", result.formatted_code)
        self.assertTrue(any("single quotes" in change for change in result.changes_made))
    
    def test_apply_quote_style_double(self):
        """Test converting to double quotes."""
        self.config.coding_standards.quote_style = "double"
        manager = StandardsManager(self.config)
        
        code = """print('hello world')"""
        
        result = manager.apply_coding_standards(code)
        
        self.assertIn('"hello world"', result.formatted_code)
        self.assertTrue(any("double quotes" in change for change in result.changes_made))
    
    def test_apply_trailing_commas(self):
        """Test trailing comma application."""
        self.config.coding_standards.trailing_commas = True
        manager = StandardsManager(self.config)
        
        code = '''my_list = [
    "item1",
    "item2"
]'''
        
        result = manager.apply_coding_standards(code)
        
        # Should add trailing comma
        self.assertTrue(any("trailing comma" in change for change in result.changes_made))
    
    def test_apply_blank_lines_after_imports(self):
        """Test blank lines after imports."""
        self.config.coding_standards.blank_lines_after_imports = 2
        manager = StandardsManager(self.config)
        
        code = '''import os
import sys
def main():
    pass'''
        
        result = manager.apply_coding_standards(code)
        
        # Should add blank lines after imports
        self.assertTrue(any("blank lines after imports" in change for change in result.changes_made))
    
    def test_apply_naming_conventions_function(self):
        """Test function naming convention application."""
        code = '''def TestFunction():
    pass'''
        
        result = self.standards_manager.apply_coding_standards(code)
        
        # Should rename function to snake_case
        self.assertIn("test_function", result.formatted_code)
        self.assertTrue(any("Renamed function" in change for change in result.changes_made))
    
    def test_apply_naming_conventions_class(self):
        """Test class naming convention application."""
        code = '''class test_class:
    pass'''
        
        result = self.standards_manager.apply_coding_standards(code)
        
        # Should rename class to PascalCase
        self.assertIn("TestClass", result.formatted_code)
        self.assertTrue(any("Renamed class" in change for change in result.changes_made))
    
    def test_organize_imports(self):
        """Test import organization."""
        self.config.output_preferences.organize_imports = True
        self.config.output_preferences.sort_imports = True
        manager = StandardsManager(self.config)
        
        code = '''from mymodule import something
import sys
import os
from .local import local_func

def main():
    pass'''
        
        result = manager.apply_coding_standards(code)
        
        # Should organize imports
        self.assertTrue(any("Organized and sorted imports" in change for change in result.changes_made))
    
    def test_apply_output_preferences_with_header(self):
        """Test applying output preferences with file header."""
        self.config.output_preferences.file_header_template = "# This is a header"
        manager = StandardsManager(self.config)
        
        code = '''def main():
    pass'''
        
        result = manager.apply_output_preferences(code, "module")
        
        self.assertIn("# This is a header", result)
    
    def test_apply_output_preferences_remove_type_hints(self):
        """Test removing type hints."""
        self.config.output_preferences.include_type_hints = False
        manager = StandardsManager(self.config)
        
        code = '''def func(x: int) -> str:
    return str(x)'''
        
        result = manager.apply_output_preferences(code)
        
        # Should remove type hints
        self.assertNotIn(": int", result)
        self.assertNotIn("-> str", result)
    
    def test_apply_output_preferences_remove_docstrings(self):
        """Test removing docstrings."""
        self.config.output_preferences.include_docstrings = False
        manager = StandardsManager(self.config)
        
        code = '''def func():
    """This is a docstring."""
    pass'''
        
        result = manager.apply_output_preferences(code)
        
        # Should remove docstring
        self.assertNotIn("This is a docstring", result)
    
    def test_apply_output_preferences_remove_comments(self):
        """Test removing comments."""
        self.config.output_preferences.include_comments = False
        manager = StandardsManager(self.config)
        
        code = '''def func():
    # This is a comment
    pass'''
        
        result = manager.apply_output_preferences(code)
        
        # Should remove comment
        self.assertNotIn("# This is a comment", result)
    
    def test_check_python_version_compatibility_valid(self):
        """Test Python version compatibility check with valid code."""
        self.config.python_version = "3.8"
        manager = StandardsManager(self.config)
        
        code = '''def func():
    return "hello"'''
        
        is_compatible, issues = manager.check_python_version_compatibility(code)
        
        self.assertTrue(is_compatible)
        self.assertEqual(len(issues), 0)
    
    def test_check_python_version_compatibility_f_strings(self):
        """Test Python version compatibility with f-strings."""
        self.config.python_version = "3.5"
        manager = StandardsManager(self.config)
        
        code = '''name = "world"
print(f"Hello {name}")'''
        
        is_compatible, issues = manager.check_python_version_compatibility(code)
        
        self.assertFalse(is_compatible)
        self.assertTrue(any("f-strings" in issue for issue in issues))
    
    def test_check_python_version_compatibility_walrus_operator(self):
        """Test Python version compatibility with walrus operator."""
        self.config.python_version = "3.7"
        manager = StandardsManager(self.config)
        
        code = '''if (n := len(items)) > 10:
    print(f"Too many items: {n}")'''
        
        is_compatible, issues = manager.check_python_version_compatibility(code)
        
        self.assertFalse(is_compatible)
        self.assertTrue(any("Walrus operator" in issue for issue in issues))
    
    def test_check_python_version_compatibility_syntax_error(self):
        """Test Python version compatibility with syntax error."""
        code = '''def func(
    invalid syntax'''
        
        is_compatible, issues = self.standards_manager.check_python_version_compatibility(code)
        
        self.assertFalse(is_compatible)
        self.assertTrue(any("Syntax error" in issue for issue in issues))
    
    def test_get_naming_convention_for_type(self):
        """Test getting naming convention for identifier types."""
        self.assertEqual(
            self.standards_manager.get_naming_convention_for_type("function"),
            "snake_case"
        )
        self.assertEqual(
            self.standards_manager.get_naming_convention_for_type("class"),
            "PascalCase"
        )
        self.assertEqual(
            self.standards_manager.get_naming_convention_for_type("constant"),
            "UPPER_CASE"
        )
    
    def test_validate_identifier_name_snake_case(self):
        """Test validating snake_case identifiers."""
        is_valid, suggested = self.standards_manager.validate_identifier_name(
            "valid_name", "function"
        )
        self.assertTrue(is_valid)
        self.assertIsNone(suggested)
        
        is_valid, suggested = self.standards_manager.validate_identifier_name(
            "InvalidName", "function"
        )
        self.assertFalse(is_valid)
        self.assertEqual(suggested, "invalid_name")
    
    def test_validate_identifier_name_pascal_case(self):
        """Test validating PascalCase identifiers."""
        is_valid, suggested = self.standards_manager.validate_identifier_name(
            "ValidName", "class"
        )
        self.assertTrue(is_valid)
        self.assertIsNone(suggested)
        
        is_valid, suggested = self.standards_manager.validate_identifier_name(
            "invalid_name", "class"
        )
        self.assertFalse(is_valid)
        self.assertEqual(suggested, "InvalidName")
    
    def test_validate_identifier_name_upper_case(self):
        """Test validating UPPER_CASE identifiers."""
        is_valid, suggested = self.standards_manager.validate_identifier_name(
            "VALID_CONSTANT", "constant"
        )
        self.assertTrue(is_valid)
        self.assertIsNone(suggested)
        
        is_valid, suggested = self.standards_manager.validate_identifier_name(
            "invalid_constant", "constant"
        )
        self.assertFalse(is_valid)
        self.assertEqual(suggested, "INVALID_CONSTANT")
    
    def test_is_stdlib_import(self):
        """Test standard library import detection."""
        self.assertTrue(self.standards_manager._is_stdlib_import("import os"))
        self.assertTrue(self.standards_manager._is_stdlib_import("from sys import argv"))
        self.assertTrue(self.standards_manager._is_stdlib_import("import json"))
        self.assertFalse(self.standards_manager._is_stdlib_import("import requests"))
        self.assertFalse(self.standards_manager._is_stdlib_import("from mymodule import func"))
    
    def test_to_snake_case(self):
        """Test converting names to snake_case."""
        self.assertEqual(self.standards_manager._to_snake_case("CamelCase"), "camel_case")
        self.assertEqual(self.standards_manager._to_snake_case("XMLParser"), "xml_parser")
        self.assertEqual(self.standards_manager._to_snake_case("already_snake"), "already_snake")
    
    def test_to_pascal_case(self):
        """Test converting names to PascalCase."""
        self.assertEqual(self.standards_manager._to_pascal_case("snake_case"), "SnakeCase")
        self.assertEqual(self.standards_manager._to_pascal_case("already_pascal"), "AlreadyPascal")
        self.assertEqual(self.standards_manager._to_pascal_case("single"), "Single")
    
    def test_to_upper_case(self):
        """Test converting names to UPPER_CASE."""
        self.assertEqual(self.standards_manager._to_upper_case("CamelCase"), "CAMEL_CASE")
        self.assertEqual(self.standards_manager._to_upper_case("snake_case"), "SNAKE_CASE")
        self.assertEqual(self.standards_manager._to_upper_case("ALREADY_UPPER"), "ALREADY_UPPER")
    
    def test_get_python_features(self):
        """Test getting Python features for different versions."""
        # Test Python 3.6
        features_36 = self.standards_manager._get_python_features("3.6")
        self.assertTrue(features_36['f_strings'])
        self.assertTrue(features_36['type_hints'])
        self.assertFalse(features_36['walrus_operator'])
        self.assertFalse(features_36['match_statement'])
        
        # Test Python 3.8
        features_38 = self.standards_manager._get_python_features("3.8")
        self.assertTrue(features_38['walrus_operator'])
        self.assertFalse(features_38['match_statement'])
        
        # Test Python 3.10
        features_310 = self.standards_manager._get_python_features("3.10")
        self.assertTrue(features_310['match_statement'])
        self.assertTrue(features_310['union_types'])
    
    def test_apply_coding_standards_error_handling(self):
        """Test error handling in apply_coding_standards."""
        # Test with invalid code that might cause issues
        invalid_code = "def func(\n    invalid syntax"
        
        # Should handle gracefully and return some result
        result = self.standards_manager.apply_coding_standards(invalid_code)
        self.assertIsInstance(result, CodeFormatting)


if __name__ == '__main__':
    unittest.main()