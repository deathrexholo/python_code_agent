"""
Unit tests for the CoverageAnalyzer class.

Tests the analysis of test coverage for Python code.
"""

import unittest
from unittest.mock import patch, MagicMock

from python_code_agent.quality.coverage_analyzer import CoverageAnalyzer


class TestCoverageAnalyzer(unittest.TestCase):
    """Test cases for CoverageAnalyzer."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.analyzer = CoverageAnalyzer()
        
        # Sample source and test code for testing
        self.source_code = '''
        def add(a, b):
            """Add two numbers together."""
            return a + b
            
        def subtract(a, b):
            """Subtract b from a."""
            return a - b
            
        def multiply(a, b):
            """Multiply two numbers."""
            return a * b
            
        def divide(a, b):
            """Divide a by b."""
            if b == 0:
                raise ValueError("Cannot divide by zero")
            return a / b
        '''
        
        self.test_code = '''
        import unittest
        from mymodule import add, divide
        
        class TestMathFunctions(unittest.TestCase):
            """Test cases for math functions."""
            
            def test_add(self):
                """Test addition function."""
                self.assertEqual(add(2, 3), 5)
                self.assertEqual(add(-1, 1), 0)
            
            def test_divide(self):
                """Test division function."""
                self.assertEqual(divide(6, 3), 2.0)
                with self.assertRaises(ValueError):
                    divide(10, 0)
        '''
        
        self.complex_source = '''
        class DataProcessor:
            """Process data with various operations."""
            
            def __init__(self, data):
                """Initialize with data."""
                self.data = data
            
            def filter(self, condition):
                """Filter data based on condition."""
                return [item for item in self.data if condition(item)]
            
            def transform(self, func):
                """Transform data using given function."""
                return [func(item) for item in self.data]
            
            def process(self, filter_cond, transform_func):
                """Filter and transform data."""
                filtered = self.filter(filter_cond)
                return self.transform(transform_func)
        '''
        
        self.complex_test = '''
        import unittest
        from mymodule import DataProcessor
        
        class TestDataProcessor(unittest.TestCase):
            """Test cases for DataProcessor class."""
            
            def setUp(self):
                """Set up test data."""
                self.data = [1, 2, 3, 4, 5]
                self.processor = DataProcessor(self.data)
            
            def test_filter(self):
                """Test filter method."""
                result = self.processor.filter(lambda x: x % 2 == 0)
                self.assertEqual(result, [2, 4])
            
            def test_transform(self):
                """Test transform method."""
                result = self.processor.transform(lambda x: x * 2)
                self.assertEqual(result, [2, 4, 6, 8, 10])
            
            def test_process(self):
                """Test process method."""
                result = self.processor.process(
                    lambda x: x > 2,
                    lambda x: x * 10
                )
                self.assertEqual(result, [30, 40, 50])
        '''
    
    def test_analyze_coverage_structure(self):
        """Test the structure of coverage analysis results."""
        report = self.analyzer.analyze_coverage(self.source_code, self.test_code)
        
        # Check top-level report structure
        self.assertIn('overall_coverage', report)
        self.assertIn('line_coverage', report)
        self.assertIn('function_coverage', report)
        self.assertIn('branch_coverage', report)
        self.assertIn('test_quality', report)
        self.assertIn('uncovered_lines', report)
        self.assertIn('coverage_gaps', report)
        self.assertIn('recommendations', report)
    
    def test_line_coverage_calculation(self):
        """Test line coverage calculation."""
        report = self.analyzer.analyze_coverage(self.source_code, self.test_code)
        line_cov = report['line_coverage']
        
        self.assertIn('covered_lines', line_cov)
        self.assertIn('total_lines', line_cov)
        self.assertIn('percentage', line_cov)
        
        # With the test code provided, we should have partial coverage
        self.assertGreater(line_cov['percentage'], 0.0)
        self.assertLess(line_cov['percentage'], 100.0)
    
    def test_function_coverage_calculation(self):
        """Test function coverage calculation."""
        report = self.analyzer.analyze_coverage(self.source_code, self.test_code)
        func_cov = report['function_coverage']
        
        self.assertIn('covered_functions', func_cov)
        self.assertIn('total_functions', func_cov)
        self.assertIn('percentage', func_cov)
        self.assertIn('covered', func_cov)
        self.assertIn('uncovered', func_cov)
        
        # Should have 2 out of 4 functions covered (add and divide)
        self.assertEqual(func_cov['covered_functions'], 2)
        self.assertEqual(func_cov['total_functions'], 4)
        self.assertEqual(func_cov['percentage'], 50.0)
    
    def test_branch_coverage_estimation(self):
        """Test branch coverage estimation."""
        report = self.analyzer.analyze_coverage(self.source_code, self.test_code)
        branch_cov = report['branch_coverage']
        
        self.assertIn('covered_branches', branch_cov)
        self.assertIn('total_branches', branch_cov)
        self.assertIn('percentage', branch_cov)
        
        # Should have at least one branch (in divide function)
        self.assertGreater(branch_cov['total_branches'], 0)
    
    def test_test_quality_assessment(self):
        """Test quality assessment of test cases."""
        report = self.analyzer.analyze_coverage(self.source_code, self.test_code)
        test_quality = report['test_quality']
        
        self.assertIn('test_count', test_quality)
        self.assertIn('assertion_count', test_quality)
        self.assertIn('average_assertions_per_test', test_quality)
        self.assertIn('test_cases', test_quality)
        
        # Should have 2 test methods
        self.assertEqual(test_quality['test_count'], 2)
        self.assertGreaterEqual(test_quality['assertion_count'], 3)
    
    def test_uncovered_lines_detection(self):
        """Test detection of uncovered lines."""
        report = self.analyzer.analyze_coverage(self.source_code, self.test_code)
        uncovered = report['uncovered_lines']
        
        self.assertIsInstance(uncovered, list)
        
        # Should report lines from subtract and multiply functions
        self.assertGreater(len(uncovered), 0)
        
        # Check structure of uncovered line entries
        for line in uncovered:
            self.assertIn('line_number', line)
            self.assertIn('function_name', line)
            self.assertIn('code', line)
    
    def test_complex_coverage_analysis(self):
        """Test coverage analysis for more complex code."""
        report = self.analyzer.analyze_coverage(
            self.complex_source, 
            self.complex_test
        )
        
        # Should have some coverage
        self.assertGreater(report['line_coverage']['percentage'], 0.0)
        
        # Should detect some uncovered lines
        self.assertGreater(len(report['uncovered_lines']), 0)
        
        # Should provide recommendations
        self.assertGreater(len(report['recommendations']), 0)
    
    def test_error_handling(self):
        """Test error handling with invalid code."""
        # Test with invalid source code
        invalid_source = "def invalid-python: pass"
        report = self.analyzer.analyze_coverage(invalid_source, self.test_code)
        self.assertIn('error', report)
        
        # Test with invalid test code
        invalid_test = "def test_invalid: pass"
        report = self.analyzer.analyze_coverage(self.source_code, invalid_test)
        self.assertIn('error', report)
    
    def test_coverage_recommendations(self):
        """Test generation of coverage improvement recommendations."""
        report = self.analyzer.analyze_coverage(self.source_code, self.test_code)
        recommendations = report['recommendations']
        
        self.assertIsInstance(recommendations, list)
        self.assertGreater(len(recommendations), 0)
        
        # Should recommend testing untested functions
        self.assertTrue(any("subtract" in rec.lower() for rec in recommendations))
        self.assertTrue(any("multiply" in rec.lower() for rec in recommendations))


if __name__ == '__main__':
    unittest.main()
