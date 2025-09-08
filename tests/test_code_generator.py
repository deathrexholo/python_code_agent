"""
Unit tests for the CodeGenerator class and related components.

This module tests the base code generation functionality including
template management, code formatting, and core generator methods.
"""

import unittest
from unittest.mock import Mock, patch
from string import Template

from python_code_agent.generator.code_generator import (
    CodeGenerator, CodeTemplate, TemplateManager, CodeFormatter
)
from python_code_agent.models import (
    FunctionSpec, ClassSpec, ModuleSpec, Parameter, Attribute, Import, Constant
)
from python_code_agent.exceptions import CodeGenerationError


class TestCodeTemplate(unittest.TestCase):
    """Test cases for CodeTemplate class."""
    
    def test_init(self):
        """Test CodeTemplate initialization."""
        template_str = "def ${name}(): pass"
        required_vars = ["name"]
        template = CodeTemplate(template_str, required_vars)
        
        self.assertIsInstance(template.template, Template)
        self.assertEqual(template.required_vars, required_vars)
    
    def test_render_success(self):
        """Test successful template rendering."""
        template_str = "def ${name}(${params}): ${body}"
        template = CodeTemplate(template_str, ["name", "params", "body"])
        
        result = template.render(name="test_func", params="x, y", body="return x + y")
        expected = "def test_func(x, y): return x + y"
        
        self.assertEqual(result, expected)
    
    def test_render_missing_required_vars(self):
        """Test template rendering with missing required variables."""
        template_str = "def ${name}(): pass"
        template = CodeTemplate(template_str, ["name"])
        
        with self.assertRaises(CodeGenerationError) as context:
            template.render()
        
        self.assertIn("Missing required template variables", str(context.exception))
        self.assertEqual(context.exception.generation_stage, "template_rendering")
    
    def test_render_with_optional_vars(self):
        """Test template rendering with optional variables."""
        template_str = "def ${name}(${params}): ${body}"
        template = CodeTemplate(template_str, ["name"])
        
        result = template.render(name="test_func", params="x", body="pass")
        expected = "def test_func(x): pass"
        
        self.assertEqual(result, expected)
    
    def test_render_template_error(self):
        """Test template rendering with template errors."""
        # Mock the template to raise an exception during substitution
        template_str = "def ${name}(): pass"
        template = CodeTemplate(template_str)
        
        # Mock the template.safe_substitute to raise an exception
        with patch.object(template.template, 'safe_substitute', side_effect=ValueError("Mock error")):
            with self.assertRaises(CodeGenerationError) as context:
                template.render(name="test")
            
            self.assertIn("Template rendering failed", str(context.exception))


class TestTemplateManager(unittest.TestCase):
    """Test cases for TemplateManager class."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.manager = TemplateManager()
    
    def test_init_loads_default_templates(self):
        """Test that initialization loads default templates."""
        expected_templates = ['function', 'class', 'module', 'method']
        
        for template_name in expected_templates:
            self.assertIn(template_name, self.manager._templates)
    
    def test_get_template_success(self):
        """Test successful template retrieval."""
        template = self.manager.get_template('function')
        
        self.assertIsInstance(template, CodeTemplate)
        self.assertIn('name', template.required_vars)
    
    def test_get_template_not_found(self):
        """Test template retrieval for non-existent template."""
        with self.assertRaises(CodeGenerationError) as context:
            self.manager.get_template('nonexistent')
        
        self.assertIn("Template 'nonexistent' not found", str(context.exception))
        self.assertEqual(context.exception.generation_stage, "template_lookup")
    
    def test_add_template(self):
        """Test adding a custom template."""
        custom_template = CodeTemplate("custom ${name}", ["name"])
        self.manager.add_template('custom', custom_template)
        
        retrieved = self.manager.get_template('custom')
        self.assertEqual(retrieved, custom_template)
    
    def test_list_templates(self):
        """Test listing all available templates."""
        templates = self.manager.list_templates()
        
        self.assertIsInstance(templates, list)
        self.assertIn('function', templates)
        self.assertIn('class', templates)
        self.assertIn('module', templates)
        self.assertIn('method', templates)


class TestCodeFormatter(unittest.TestCase):
    """Test cases for CodeFormatter class."""
    
    def test_format_parameters_empty(self):
        """Test formatting empty parameter list."""
        result = CodeFormatter.format_parameters([])
        self.assertEqual(result, "")
    
    def test_format_parameters_simple(self):
        """Test formatting simple parameters."""
        params = [
            Parameter("x"),
            Parameter("y")
        ]
        
        result = CodeFormatter.format_parameters(params)
        self.assertEqual(result, "x, y")
    
    def test_format_parameters_with_types(self):
        """Test formatting parameters with type annotations."""
        params = [
            Parameter("x", param_type=int),
            Parameter("y", param_type=str)
        ]
        
        result = CodeFormatter.format_parameters(params)
        self.assertEqual(result, "x: int, y: str")
    
    def test_format_parameters_with_defaults(self):
        """Test formatting parameters with default values."""
        params = [
            Parameter("x", default_value=10),
            Parameter("name", default_value="test")
        ]
        
        result = CodeFormatter.format_parameters(params)
        self.assertEqual(result, 'x = 10, name = "test"')
    
    def test_format_parameters_complete(self):
        """Test formatting parameters with types and defaults."""
        params = [
            Parameter("x", param_type=int, default_value=0),
            Parameter("name", param_type=str, default_value="default")
        ]
        
        result = CodeFormatter.format_parameters(params)
        self.assertEqual(result, 'x: int = 0, name: str = "default"')
    
    def test_format_return_annotation_none(self):
        """Test formatting None return annotation."""
        result = CodeFormatter.format_return_annotation(None)
        self.assertEqual(result, "")
    
    def test_format_return_annotation_type(self):
        """Test formatting return type annotation."""
        result = CodeFormatter.format_return_annotation(int)
        self.assertEqual(result, " -> int")
    
    def test_format_inheritance_empty(self):
        """Test formatting empty inheritance."""
        result = CodeFormatter.format_inheritance([])
        self.assertEqual(result, "")
    
    def test_format_inheritance_single(self):
        """Test formatting single inheritance."""
        result = CodeFormatter.format_inheritance(["BaseClass"])
        self.assertEqual(result, "(BaseClass)")
    
    def test_format_inheritance_multiple(self):
        """Test formatting multiple inheritance."""
        result = CodeFormatter.format_inheritance(["Base1", "Base2"])
        self.assertEqual(result, "(Base1, Base2)")
    
    def test_format_imports_empty(self):
        """Test formatting empty imports."""
        result = CodeFormatter.format_imports([])
        self.assertEqual(result, "")
    
    def test_format_imports_simple(self):
        """Test formatting simple imports."""
        imports = [
            Import("os"),
            Import("sys")
        ]
        
        result = CodeFormatter.format_imports(imports)
        expected = "import os\nimport sys"
        self.assertEqual(result, expected)
    
    def test_format_imports_with_alias(self):
        """Test formatting imports with aliases."""
        imports = [
            Import("numpy", alias="np"),
            Import("pandas", alias="pd")
        ]
        
        result = CodeFormatter.format_imports(imports)
        expected = "import numpy as np\nimport pandas as pd"
        self.assertEqual(result, expected)
    
    def test_format_imports_from_import(self):
        """Test formatting from imports."""
        imports = [
            Import("os", items=["path", "environ"], is_from_import=True),
            Import("typing", items=["List", "Dict"], is_from_import=True)
        ]
        
        result = CodeFormatter.format_imports(imports)
        expected = "from os import path, environ\nfrom typing import List, Dict"
        self.assertEqual(result, expected)
    
    def test_format_docstring_empty(self):
        """Test formatting empty docstring."""
        result = CodeFormatter.format_docstring("")
        self.assertEqual(result, "TODO: Add docstring")
    
    def test_format_docstring_simple(self):
        """Test formatting simple docstring."""
        docstring = "This is a test function."
        result = CodeFormatter.format_docstring(docstring)
        self.assertEqual(result, "This is a test function.")
    
    def test_format_docstring_with_indent(self):
        """Test formatting docstring with indentation."""
        docstring = "This is a test function."
        result = CodeFormatter.format_docstring(docstring, indent_level=4)
        self.assertEqual(result, "    This is a test function.")
    
    def test_indent_code(self):
        """Test code indentation."""
        code = "def test():\n    pass"
        result = CodeFormatter.indent_code(code, 4)
        expected = "    def test():\n        pass"
        self.assertEqual(result, expected)
    
    def test_indent_code_zero_level(self):
        """Test code indentation with zero level."""
        code = "def test():\n    pass"
        result = CodeFormatter.indent_code(code, 0)
        self.assertEqual(result, code)
    
    def test_clean_code(self):
        """Test code cleaning."""
        code = "\n\n\ndef test():   \n    pass   \n\n\n"
        result = CodeFormatter.clean_code(code)
        expected = "def test():\n    pass"
        self.assertEqual(result, expected)


class TestCodeGenerator(unittest.TestCase):
    """Test cases for CodeGenerator class."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.generator = CodeGenerator()
    
    def test_init_default(self):
        """Test CodeGenerator initialization with defaults."""
        generator = CodeGenerator()
        
        self.assertIsInstance(generator.template_manager, TemplateManager)
        self.assertIsInstance(generator.formatter, CodeFormatter)
    
    def test_init_custom_template_manager(self):
        """Test CodeGenerator initialization with custom template manager."""
        custom_manager = TemplateManager()
        generator = CodeGenerator(custom_manager)
        
        self.assertEqual(generator.template_manager, custom_manager)
    
    def test_generate_function_simple(self):
        """Test generating a simple function."""
        spec = FunctionSpec("test_func", docstring="A simple test function.")
        
        result = self.generator.generate_function(spec)
        
        self.assertIn("def test_func():", result)
        self.assertIn('"""A simple test function."""', result)
        self.assertIn("# TODO: Implement this function", result)
        self.assertIn("pass", result)
    
    def test_generate_function_with_parameters(self):
        """Test generating a function with parameters."""
        params = [
            Parameter("x", param_type=int),
            Parameter("y", param_type=str, default_value="default")
        ]
        spec = FunctionSpec("add_values", parameters=params, docstring="Add two values.")
        
        result = self.generator.generate_function(spec)
        
        self.assertIn("def add_values(x: int, y: str = \"default\"):", result)
        self.assertIn('"""Add two values."""', result)
    
    def test_generate_function_with_return_type(self):
        """Test generating a function with return type annotation."""
        spec = FunctionSpec("get_number", return_type=int, docstring="Get a number.")
        
        result = self.generator.generate_function(spec)
        
        self.assertIn("def get_number() -> int:", result)
        self.assertIn('"""Get a number."""', result)
    
    def test_generate_function_async(self):
        """Test generating an async function."""
        spec = FunctionSpec("async_func", is_async=True, docstring="An async function.")
        
        result = self.generator.generate_function(spec)
        
        self.assertIn("async def async_func():", result)
        self.assertIn('"""An async function."""', result)
    
    def test_generate_function_with_decorators(self):
        """Test generating a function with decorators."""
        spec = FunctionSpec(
            "decorated_func",
            decorators=["property", "staticmethod"],
            docstring="A decorated function."
        )
        
        result = self.generator.generate_function(spec)
        
        self.assertIn("@property", result)
        self.assertIn("@staticmethod", result)
        self.assertIn("def decorated_func():", result)
    
    def test_generate_function_with_implementation_notes(self):
        """Test generating a function with implementation notes."""
        spec = FunctionSpec(
            "complex_func",
            implementation_notes=["Use algorithm X", "Handle edge case Y"],
            docstring="A complex function."
        )
        
        result = self.generator.generate_function(spec)
        
        self.assertIn("# Use algorithm X", result)
        self.assertIn("# Handle edge case Y", result)
        self.assertIn("def complex_func():", result)
    
    def test_generate_function_empty_name(self):
        """Test generating a function with empty name raises error."""
        spec = FunctionSpec("")
        
        with self.assertRaises(CodeGenerationError) as context:
            self.generator.generate_function(spec)
        
        self.assertIn("Function name is required", str(context.exception))
        self.assertEqual(context.exception.generation_stage, "function_validation")
    
    def test_generate_function_none_name(self):
        """Test generating a function with None name raises error."""
        spec = FunctionSpec(None)
        
        with self.assertRaises(CodeGenerationError) as context:
            self.generator.generate_function(spec)
        
        self.assertIn("Function name is required", str(context.exception))
    
    def test_generate_function_complete(self):
        """Test generating a complete function with all features."""
        params = [
            Parameter("data", param_type=list),
            Parameter("threshold", param_type=float, default_value=0.5)
        ]
        spec = FunctionSpec(
            "process_data",
            parameters=params,
            return_type=dict,
            docstring="Process data with given threshold.",
            implementation_notes=["Validate input data", "Apply threshold filter"],
            decorators=["staticmethod"],
            is_async=False
        )
        
        result = self.generator.generate_function(spec)
        
        self.assertIn("@staticmethod", result)
        self.assertIn("def process_data(data: list, threshold: float = 0.5) -> dict:", result)
        self.assertIn('"""Process data with given threshold."""', result)
        self.assertIn("# Validate input data", result)
        self.assertIn("# Apply threshold filter", result)
        self.assertIn("pass", result)
    
    def test_generate_class_simple(self):
        """Test generating a simple class."""
        spec = ClassSpec("TestClass", docstring="A simple test class.")
        
        result = self.generator.generate_class(spec)
        
        self.assertIn("class TestClass:", result)
        self.assertIn('"""A simple test class."""', result)
        self.assertIn("pass", result)
    
    def test_generate_class_with_inheritance(self):
        """Test generating a class with inheritance."""
        spec = ClassSpec(
            "ChildClass",
            base_classes=["BaseClass", "Mixin"],
            docstring="A child class."
        )
        
        result = self.generator.generate_class(spec)
        
        self.assertIn("class ChildClass(BaseClass, Mixin):", result)
        self.assertIn('"""A child class."""', result)
    
    def test_generate_class_with_attributes(self):
        """Test generating a class with attributes."""
        attributes = [
            Attribute("name", attr_type=str, default_value="default"),
            Attribute("count", attr_type=int, default_value=0)
        ]
        spec = ClassSpec("DataClass", attributes=attributes, docstring="A data class.")
        
        result = self.generator.generate_class(spec)
        
        self.assertIn("class DataClass:", result)
        self.assertIn('name = "default"', result)
        self.assertIn("count = 0", result)
        self.assertIn("def __init__(self, name: str = \"default\", count: int = 0):", result)
        self.assertIn("self.name = name", result)
        self.assertIn("self.count = count", result)
    
    def test_generate_class_with_methods(self):
        """Test generating a class with methods."""
        methods = [
            FunctionSpec("get_value", return_type=str, docstring="Get the value."),
            FunctionSpec("set_value", parameters=[Parameter("value", param_type=str)], docstring="Set the value.")
        ]
        spec = ClassSpec("ValueClass", methods=methods, docstring="A value class.")
        
        result = self.generator.generate_class(spec)
        
        self.assertIn("class ValueClass:", result)
        self.assertIn("def get_value(self) -> str:", result)
        self.assertIn("def set_value(self, value: str):", result)
        self.assertIn('"""Get the value."""', result)
        self.assertIn('"""Set the value."""', result)
    
    def test_generate_class_with_decorators(self):
        """Test generating a class with decorators."""
        spec = ClassSpec(
            "DecoratedClass",
            decorators=["dataclass", "frozen"],
            docstring="A decorated class."
        )
        
        result = self.generator.generate_class(spec)
        
        self.assertIn("@dataclass", result)
        self.assertIn("@frozen", result)
        self.assertIn("class DecoratedClass:", result)
    
    def test_generate_class_empty_name(self):
        """Test generating a class with empty name raises error."""
        spec = ClassSpec("")
        
        with self.assertRaises(CodeGenerationError) as context:
            self.generator.generate_class(spec)
        
        self.assertIn("Class name is required", str(context.exception))
        self.assertEqual(context.exception.generation_stage, "class_validation")
    
    def test_generate_class_complete(self):
        """Test generating a complete class with all features."""
        attributes = [
            Attribute("data", attr_type=list, description="The data storage")
        ]
        methods = [
            FunctionSpec(
                "process",
                parameters=[Parameter("item", param_type=str)],
                return_type=bool,
                docstring="Process an item.",
                implementation_notes=["Validate item", "Add to data"]
            )
        ]
        spec = ClassSpec(
            "CompleteClass",
            base_classes=["BaseProcessor"],
            attributes=attributes,
            methods=methods,
            docstring="A complete class example.",
            decorators=["dataclass"]
        )
        
        result = self.generator.generate_class(spec)
        
        self.assertIn("@dataclass", result)
        self.assertIn("class CompleteClass(BaseProcessor):", result)
        self.assertIn('"""A complete class example."""', result)
        self.assertIn("data: list  # The data storage", result)
        self.assertIn("def __init__(self, data: list):", result)
        self.assertIn("def process(self, item: str) -> bool:", result)
        self.assertIn("# Validate item", result)
        self.assertIn("# Add to data", result)
    
    def test_generate_class_async_method(self):
        """Test generating a class with async method."""
        methods = [
            FunctionSpec("async_method", is_async=True, docstring="An async method.")
        ]
        spec = ClassSpec("AsyncClass", methods=methods, docstring="A class with async method.")
        
        result = self.generator.generate_class(spec)
        
        self.assertIn("class AsyncClass:", result)
        self.assertIn("async def async_method(self):", result)
        self.assertIn('"""An async method."""', result)
    
    def test_generate_module_simple(self):
        """Test generating a simple module."""
        spec = ModuleSpec("test_module", docstring="A simple test module.")
        
        result = self.generator.generate_module(spec)
        
        self.assertIn('"""A simple test module."""', result)
    
    def test_generate_module_with_imports(self):
        """Test generating a module with imports."""
        imports = [
            Import("os"),
            Import("sys"),
            Import("typing", items=["List", "Dict"], is_from_import=True)
        ]
        spec = ModuleSpec("test_module", imports=imports, docstring="Module with imports.")
        
        result = self.generator.generate_module(spec)
        
        self.assertIn("import os", result)
        self.assertIn("import sys", result)
        self.assertIn("from typing import List, Dict", result)
        self.assertIn('"""Module with imports."""', result)
    
    def test_generate_module_with_constants(self):
        """Test generating a module with constants."""
        constants = [
            Constant("VERSION", "1.0.0", const_type=str, description="Module version"),
            Constant("MAX_SIZE", 100, const_type=int, description="Maximum size")
        ]
        spec = ModuleSpec("test_module", constants=constants, docstring="Module with constants.")
        
        result = self.generator.generate_module(spec)
        
        self.assertIn('VERSION: str = "1.0.0"  # Module version', result)
        self.assertIn("MAX_SIZE: int = 100  # Maximum size", result)
        self.assertIn('"""Module with constants."""', result)
    
    def test_generate_module_with_functions(self):
        """Test generating a module with functions."""
        functions = [
            FunctionSpec("helper_func", docstring="A helper function."),
            FunctionSpec("main_func", parameters=[Parameter("arg", param_type=str)], docstring="Main function.")
        ]
        spec = ModuleSpec("test_module", functions=functions, docstring="Module with functions.")
        
        result = self.generator.generate_module(spec)
        
        self.assertIn("def helper_func():", result)
        self.assertIn("def main_func(arg: str):", result)
        self.assertIn('"""A helper function."""', result)
        self.assertIn('"""Main function."""', result)
        self.assertIn('"""Module with functions."""', result)
    
    def test_generate_module_with_classes(self):
        """Test generating a module with classes."""
        classes = [
            ClassSpec("DataClass", docstring="A data class."),
            ClassSpec("HelperClass", docstring="A helper class.")
        ]
        spec = ModuleSpec("test_module", classes=classes, docstring="Module with classes.")
        
        result = self.generator.generate_module(spec)
        
        self.assertIn("class DataClass:", result)
        self.assertIn("class HelperClass:", result)
        self.assertIn('"""A data class."""', result)
        self.assertIn('"""A helper class."""', result)
        self.assertIn('"""Module with classes."""', result)
    
    def test_generate_module_empty_name(self):
        """Test generating a module with empty name raises error."""
        spec = ModuleSpec("")
        
        with self.assertRaises(CodeGenerationError) as context:
            self.generator.generate_module(spec)
        
        self.assertIn("Module name is required", str(context.exception))
        self.assertEqual(context.exception.generation_stage, "module_validation")
    
    def test_generate_module_complete(self):
        """Test generating a complete module with all features."""
        imports = [
            Import("os"),
            Import("typing", items=["List"], is_from_import=True)
        ]
        constants = [
            Constant("VERSION", "1.0.0", const_type=str)
        ]
        functions = [
            FunctionSpec("utility_func", docstring="A utility function.")
        ]
        classes = [
            ClassSpec("MainClass", docstring="The main class.")
        ]
        
        spec = ModuleSpec(
            "complete_module",
            imports=imports,
            constants=constants,
            functions=functions,
            classes=classes,
            docstring="A complete module example."
        )
        
        result = self.generator.generate_module(spec)
        
        self.assertIn('"""A complete module example."""', result)
        self.assertIn("import os", result)
        self.assertIn("from typing import List", result)
        self.assertIn('VERSION: str = "1.0.0"', result)
        self.assertIn("def utility_func():", result)
        self.assertIn("class MainClass:", result)
    
    def test_generate_module_default_docstring(self):
        """Test generating a module with default docstring."""
        spec = ModuleSpec("test_module")
        
        result = self.generator.generate_module(spec)
        
        self.assertIn('"""Module: test_module"""', result)
    
    def test_generate_placeholder_body_default(self):
        """Test generating default placeholder body."""
        result = self.generator._generate_placeholder_body()
        expected = "# TODO: Implement this function\npass"
        self.assertEqual(result, expected)
    
    def test_generate_placeholder_body_with_description(self):
        """Test generating placeholder body with description."""
        result = self.generator._generate_placeholder_body("user authentication")
        expected = "# TODO: Implement user authentication\npass"
        self.assertEqual(result, expected)


if __name__ == '__main__':
    unittest.main()