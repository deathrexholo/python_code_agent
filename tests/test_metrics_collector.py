"""
Unit tests for the MetricsCollector class.

Tests the collection of various code metrics from Python source code.
"""

import unittest
import ast
from unittest.mock import patch, MagicMock

from python_code_agent.quality.metrics_collector import MetricsCollector


class TestMetricsCollector(unittest.TestCase):
    """Test cases for MetricsCollector."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.collector = MetricsCollector()
        
        # Sample code snippets for testing
        self.simple_function = '''
        def add(a, b):
            """Add two numbers together."""
            return a + b
        '''
        
        self.complex_function = '''
        def process_data(data, options=None):
            """Process data with various options."""
            if not data:
                return None
                
            result = {}
            try:
                for item in data:
                    if isinstance(item, dict):
                        for k, v in item.items():
                            if options and k in options.get('exclude', []):
                                continue
                            result[k] = v * 2 if isinstance(v, (int, float)) else v
            except Exception as e:
                print(f"Error: {e}")
                return None
                
            return result
        '''
        
        self.class_code = '''
        class Calculator:
            """A simple calculator class."""
            
            def __init__(self):
                """Initialize the calculator."""
                self.memory = 0
            
            def add(self, a, b):
                """Add two numbers."""
                return a + b
            
            def multiply(self, a, b):
                """Multiply two numbers."""
                return a * b
        '''
    
    def test_collect_metrics_structure(self):
        """Test the structure of collected metrics."""
        metrics = self.collector.collect_metrics(self.simple_function)
        
        # Check top-level metrics
        self.assertIn('lines_of_code', metrics)
        self.assertIn('cyclomatic_complexity', metrics)
        self.assertIn('halstead_metrics', metrics)
        self.assertIn('structure_metrics', metrics)
        self.assertIn('import_metrics', metrics)
        self.assertIn('documentation_metrics', metrics)
        self.assertIn('naming_metrics', metrics)
        self.assertIn('duplication_metrics', metrics)
    
    def test_lines_of_code_metrics(self):
        """Test lines of code metrics collection."""
        metrics = self.collector.collect_metrics(self.simple_function)
        loc_metrics = metrics['lines_of_code']
        
        self.assertIn('total', loc_metrics)
        self.assertIn('code', loc_metrics)
        self.assertIn('blank', loc_metrics)
        self.assertIn('comments', loc_metrics)
        self.assertIn('docstrings', loc_metrics)
        self.assertIn('code_to_comment_ratio', loc_metrics)
        
        # Simple function should have more code lines than docstring lines
        self.assertGreater(loc_metrics['code'], loc_metrics['docstrings'])
    
    def test_cyclomatic_complexity(self):
        """Test cyclomatic complexity calculation."""
        # Simple function should have complexity 1
        simple_metrics = self.collector.collect_metrics(self.simple_function)
        simple_cc = simple_metrics['cyclomatic_complexity']
        self.assertEqual(simple_cc['average'], 1.0)
        self.assertEqual(simple_cc['maximum'], 1)
        self.assertEqual(simple_cc['minimum'], 1)
        
        # Complex function should have higher complexity
        complex_metrics = self.collector.collect_metrics(self.complex_function)
        complex_cc = complex_metrics['cyclomatic_complexity']
        self.assertGreater(complex_cc['average'], 3.0)
        self.assertGreater(complex_cc['maximum'], 3)
    
    def test_structure_metrics(self):
        """Test collection of structure metrics."""
        metrics = self.collector.collect_metrics(self.class_code)
        structure = metrics['structure_metrics']
        
        self.assertIn('classes', structure)
        self.assertIn('functions', structure)
        self.assertIn('methods', structure)
        self.assertIn('nested_functions', structure)
        
        # Should find 1 class and 3 methods (including __init__)
        self.assertEqual(structure['classes'], 1)
        self.assertEqual(structure['methods'], 2)  # add and multiply
    
    def test_documentation_metrics(self):
        """Test collection of documentation metrics."""
        metrics = self.collector.collect_metrics(self.class_code)
        doc_metrics = metrics['documentation_metrics']
        
        self.assertIn('module_docstring', doc_metrics)
        self.assertIn('class_docstrings', doc_metrics)
        self.assertIn('function_docstrings', doc_metrics)
        self.assertIn('docstring_coverage', doc_metrics)
        
        # Class code has docstrings for all functions and classes
        self.assertGreater(doc_metrics['docstring_coverage'], 0.8)
    
    def test_naming_metrics(self):
        """Test collection of naming convention metrics."""
        metrics = self.collector.collect_metrics(self.class_code)
        naming = metrics['naming_metrics']
        
        self.assertIn('naming_conventions', naming)
        self.assertIn('naming_issues', naming)
        
        # Well-named code should have no naming issues
        self.assertEqual(len(naming['naming_issues']), 0)
    
    def test_duplication_metrics(self):
        """Test collection of code duplication metrics."""
        # Create code with some duplication
        duplicate_code = '''
        def func1():
            x = 1 + 2
            y = x * 3
            return y
            
        def func2():
            a = 1 + 2
            b = a * 3
            return b
        '''
        
        metrics = self.collector.collect_metrics(duplicate_code)
        dup_metrics = metrics['duplication_metrics']
        
        self.assertIn('duplicate_lines', dup_metrics)
        self.assertIn('duplicate_blocks', dup_metrics)
        self.assertIn('duplication_percentage', dup_metrics)
        
        # Should detect some duplication
        self.assertGreater(dup_metrics['duplication_percentage'], 0.0)
    
    def test_error_handling(self):
        """Test error handling with invalid code."""
        # This is invalid Python code
        invalid_code = "def invalid-python: pass"
        
        # Should not raise an exception
        metrics = self.collector.collect_metrics(invalid_code)
        self.assertIn('error', metrics)


if __name__ == '__main__':
    unittest.main()
