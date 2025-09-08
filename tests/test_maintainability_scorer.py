"""
Unit tests for the MaintainabilityScorer class.

Tests the calculation of maintainability scores and detailed analysis of Python code.
"""

import unittest
from unittest.mock import patch, MagicMock
import ast

from python_code_agent.quality.maintainability_scorer import MaintainabilityScorer


class TestMaintainabilityScorer(unittest.TestCase):
    """Test cases for MaintainabilityScorer."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.scorer = MaintainabilityScorer()
        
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
        
        self.poorly_named_code = '''
        def X(y, Z):
            A = 10
            B = 20
            return y + Z + A + B
        '''
        
        self.undocumented_code = """
        def calculate(a, b):
            c = a + b
            return c * 2
        """
    
    def test_calculate_score_simple_function(self):
        """Test score calculation for a simple function."""
        score = self.scorer.calculate_score(self.simple_function)
        self.assertIsInstance(score, float)
        self.assertGreaterEqual(score, 80.0)  # Simple code should have high maintainability
    
    def test_calculate_score_complex_function(self):
        """Test score calculation for a more complex function."""
        score = self.scorer.calculate_score(self.complex_function)
        self.assertIsInstance(score, float)
        self.assertLess(score, 80.0)  # More complex code should have lower score
    
    def test_get_detailed_analysis_structure(self):
        """Test the structure of detailed analysis output."""
        analysis = self.scorer.get_detailed_analysis(self.simple_function)
        
        self.assertIn('overall_score', analysis)
        self.assertIn('complexity_analysis', analysis)
        self.assertIn('readability_analysis', analysis)
        self.assertIn('structure_analysis', analysis)
        self.assertIn('documentation_analysis', analysis)
        self.assertIn('naming_analysis', analysis)
        self.assertIn('issues', analysis)
        self.assertIn('recommendations', analysis)
    
    def test_naming_analysis_poor_naming(self):
        """Test detection of poor naming conventions."""
        analysis = self.scorer.get_detailed_analysis(self.poorly_named_code)
        naming_issues = [issue for issue in analysis['issues'] 
                        if 'naming' in issue.lower()]
        
        self.assertGreater(len(naming_issues), 0, 
                          "Should detect poor naming conventions")
    
    def test_documentation_analysis_undocumented(self):
        """Test detection of undocumented code."""
        analysis = self.scorer.get_detailed_analysis(self.undocumented_code)
        doc_issues = [issue for issue in analysis['issues'] 
                     if 'documentation' in issue.lower()]
        
        self.assertGreater(len(doc_issues), 0,
                         "Should detect missing documentation")
    
    def test_complexity_analysis(self):
        """Test complexity analysis of code."""
        analysis = self.scorer.get_detailed_analysis(self.complex_function)
        complexity = analysis['complexity_analysis']
        
        self.assertIn('average_complexity', complexity)
        self.assertIn('max_complexity', complexity)
        self.assertIn('complex_functions', complexity)
        
        # Complex function should have higher complexity score
        self.assertGreater(complexity['average_complexity'], 3.0)
    
    @patch('python_code_agent.quality.maintainability_scorer.MaintainabilityScorer._calculate_complexity_score')
    @patch('python_code_agent.quality.maintainability_scorer.MaintainabilityScorer._calculate_readability_score')
    @patch('python_code_agent.quality.maintainability_scorer.MaintainabilityScorer._calculate_structure_score')
    @patch('python_code_agent.quality.maintainability_scorer.MaintainabilityScorer._calculate_documentation_score')
    @patch('python_code_agent.quality.maintainability_scorer.MaintainabilityScorer._calculate_naming_score')
    def test_score_weights(self, mock_naming, mock_doc, mock_struct, mock_read, mock_comp):
        """Test that score weights are applied correctly."""
        # Mock component scores
        mock_comp.return_value = 80.0
        mock_read.return_value = 70.0
        mock_struct.return_value = 90.0
        mock_doc.return_value = 60.0
        mock_naming.return_value = 50.0
        
        # Expected weighted score
        expected_score = (80.0 * 0.25 +  # complexity
                         70.0 * 0.20 +  # readability
                         90.0 * 0.20 +  # structure
                         60.0 * 0.20 +  # documentation
                         50.0 * 0.15)   # naming
        
        score = self.scorer.calculate_score("dummy code")
        
        self.assertAlmostEqual(score, expected_score, places=2)
    
    def test_error_handling_invalid_code(self):
        """Test error handling with invalid Python code."""
        # This is invalid Python code
        invalid_code = "def invalid-python: pass"
        
        # Should not raise an exception
        score = self.scorer.calculate_score(invalid_code)
        self.assertEqual(score, 0.0)
        
        analysis = self.scorer.get_detailed_analysis(invalid_code)
        self.assertEqual(analysis['overall_score'], 0.0)
        self.assertIn('error', analysis)


if __name__ == '__main__':
    unittest.main()
