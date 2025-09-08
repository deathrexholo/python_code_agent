"""
Unit tests for the CodeOptimizer class.

This module tests the performance optimization functionality of the
Python Code Agent's optimization system.
"""

import unittest
import ast
from unittest.mock import patch, MagicMock

from python_code_agent.optimizer.code_optimizer import (
    CodeOptimizer, 
    OptimizationResult, 
    PerformanceAnalysis,
    PerformanceOptimizer,
    ComplexityAnalyzer,
    ReadabilityImprover,
    BestPracticesEnforcer,
    ComplexityReducer
)
from python_code_agent.exceptions import OptimizationError
from python_code_agent.models import Suggestion


class TestCodeOptimizer(unittest.TestCase):
    """Test cases for the CodeOptimizer class."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.optimizer = CodeOptimizer()
    
    def test_init(self):
        """Test CodeOptimizer initialization."""
        self.assertIsInstance(self.optimizer.optimization_rules, dict)
        self.assertIsInstance(self.optimizer.performance_patterns, dict)
        self.assertIn("loop_optimizations", self.optimizer.optimization_rules)
        self.assertIn("data_structure_optimizations", self.optimizer.optimization_rules)
    
    def test_optimize_performance_simple_code(self):
        """Test performance optimization with simple code."""
        code = """
def simple_function(x):
    return x * 2
"""
        result = self.optimizer.optimize_performance(code)
        self.assertIsInstance(result, str)
        # Should be valid Python code
        ast.parse(result)
    
    def test_optimize_performance_with_loops(self):
        """Test performance optimization with loops."""
        code = """
def process_list(items):
    result = []
    for item in items:
        result.append(item * 2)
    return result
"""
        result = self.optimizer.optimize_performance(code)
        self.assertIsInstance(result, str)
        # Should be valid Python code
        ast.parse(result)
    
    def test_optimize_performance_invalid_syntax(self):
        """Test performance optimization with invalid syntax."""
        code = "def invalid_function(:"
        
        with self.assertRaises(OptimizationError) as context:
            self.optimizer.optimize_performance(code)
        
        self.assertEqual(context.exception.optimization_type, "performance")
        self.assertEqual(context.exception.original_code, code)
    
    def test_analyze_algorithm_efficiency_simple(self):
        """Test algorithm efficiency analysis with simple code."""
        code = """
def linear_search(items, target):
    for item in items:
        if item == target:
            return True
    return False
"""
        analysis = self.optimizer.analyze_algorithm_efficiency(code)
        
        self.assertIsInstance(analysis, PerformanceAnalysis)
        self.assertIsInstance(analysis.time_complexity, str)
        self.assertIsInstance(analysis.space_complexity, str)
        self.assertIsInstance(analysis.bottlenecks, list)
        self.assertIsInstance(analysis.optimization_opportunities, list)
    
    def test_analyze_algorithm_efficiency_nested_loops(self):
        """Test algorithm efficiency analysis with nested loops."""
        code = """
def bubble_sort(arr):
    n = len(arr)
    for i in range(n):
        for j in range(0, n - i - 1):
            if arr[j] > arr[j + 1]:
                arr[j], arr[j + 1] = arr[j + 1], arr[j]
    return arr
"""
        analysis = self.optimizer.analyze_algorithm_efficiency(code)
        
        self.assertIn("O(n", analysis.time_complexity)
        self.assertTrue(len(analysis.bottlenecks) > 0)
    
    def test_analyze_algorithm_efficiency_invalid_code(self):
        """Test algorithm efficiency analysis with invalid code."""
        code = "def invalid(:"
        
        with self.assertRaises(OptimizationError) as context:
            self.optimizer.analyze_algorithm_efficiency(code)
        
        self.assertEqual(context.exception.optimization_type, "efficiency_analysis")
    
    def test_suggest_data_structure_optimizations_list_comprehension(self):
        """Test data structure optimization suggestions for list comprehensions."""
        code = """
def process_data(items):
    result = [item * 2 for item in items if item > 0]
    return result
"""
        suggestions = self.optimizer.suggest_data_structure_optimizations(code)
        
        self.assertIsInstance(suggestions, list)
        # Should suggest generator expression
        self.assertTrue(any("generator" in s.message.lower() for s in suggestions))
    
    def test_suggest_data_structure_optimizations_membership_test(self):
        """Test data structure optimization suggestions for membership testing."""
        code = """
def check_membership(item, items):
    return item in items
"""
        suggestions = self.optimizer.suggest_data_structure_optimizations(code)
        
        self.assertIsInstance(suggestions, list)
        # All suggestions should have valid line numbers
        for suggestion in suggestions:
            self.assertIsInstance(suggestion.line_number, int)
            self.assertGreater(suggestion.line_number, 0)
    
    def test_suggest_data_structure_optimizations_invalid_code(self):
        """Test data structure optimization suggestions with invalid code."""
        code = "def invalid(:"
        
        with self.assertRaises(OptimizationError) as context:
            self.optimizer.suggest_data_structure_optimizations(code)
        
        self.assertEqual(context.exception.optimization_type, "data_structure_analysis")
    
    def test_improve_readability_simple_function(self):
        """Test readability improvement with simple function."""
        code = """
def test_function(x, y):
    return x + y
"""
        result = self.optimizer.improve_readability(code)
        self.assertIsInstance(result, str)
        # Should be valid Python code
        ast.parse(result)
        # Should contain docstring
        self.assertIn('"""', result)
    
    def test_improve_readability_invalid_syntax(self):
        """Test readability improvement with invalid syntax."""
        code = "def invalid(:"
        
        with self.assertRaises(OptimizationError) as context:
            self.optimizer.improve_readability(code)
        
        self.assertEqual(context.exception.optimization_type, "readability")
    
    def test_apply_best_practices_simple_function(self):
        """Test best practices application with simple function."""
        code = """
def test_function(x, y):
    if x == None:
        return None
    return x + y
"""
        result = self.optimizer.apply_best_practices(code)
        self.assertIsInstance(result, str)
        # Should be valid Python code
        ast.parse(result)
        # Should convert == None to is None
        self.assertIn('is None', result)
    
    def test_apply_best_practices_invalid_syntax(self):
        """Test best practices application with invalid syntax."""
        code = "def invalid(:"
        
        with self.assertRaises(OptimizationError) as context:
            self.optimizer.apply_best_practices(code)
        
        self.assertEqual(context.exception.optimization_type, "best_practices")
    
    def test_reduce_code_complexity(self):
        """Test code complexity reduction."""
        code = """
def complex_function(x):
    if x > 0:
        if x < 10:
            return x * 2
        else:
            return x * 3
    else:
        return 0
"""
        result = self.optimizer.reduce_code_complexity(code)
        self.assertIsInstance(result, str)
        # Should be valid Python code
        ast.parse(result)
    
    def test_enforce_pep8_style(self):
        """Test PEP 8 style enforcement."""
        code = "def test(x,y):return x+y"
        result = self.optimizer.enforce_pep8_style(code)
        self.assertIsInstance(result, str)
        # Should have proper spacing
        self.assertIn(', ', result)
        self.assertIn(' + ', result)
    
    def test_load_optimization_rules(self):
        """Test loading of optimization rules."""
        rules = self.optimizer._load_optimization_rules()
        
        self.assertIn("loop_optimizations", rules)
        self.assertIn("data_structure_optimizations", rules)
        self.assertIn("function_optimizations", rules)
        
        # Check that rules contain expected optimizations
        self.assertIn("list_comprehension_over_loop", rules["loop_optimizations"])
        self.assertIn("set_for_membership", rules["data_structure_optimizations"])
    
    def test_load_performance_patterns(self):
        """Test loading of performance patterns."""
        patterns = self.optimizer._load_performance_patterns()
        
        self.assertIn("nested_loops", patterns)
        self.assertIn("repeated_calculations", patterns)
        self.assertIn("inefficient_string_concat", patterns)
        
        # Check that patterns have descriptions
        for pattern, description in patterns.items():
            self.assertIsInstance(description, str)
            self.assertTrue(len(description) > 0)
    
    def test_identify_bottlenecks_nested_loops(self):
        """Test identification of nested loop bottlenecks."""
        code = """
def matrix_multiply(a, b):
    result = []
    for i in range(len(a)):
        row = []
        for j in range(len(b[0])):
            sum_val = 0
            for k in range(len(b)):
                sum_val += a[i][k] * b[k][j]
            row.append(sum_val)
        result.append(row)
    return result
"""
        tree = ast.parse(code)
        bottlenecks = self.optimizer._identify_bottlenecks(tree)
        
        # Should identify nested loops
        self.assertTrue(any("nested loops" in b.lower() for b in bottlenecks))
    
    def test_find_optimization_opportunities(self):
        """Test finding optimization opportunities."""
        code = """
def process_items(items):
    result = []
    for item in items:
        if item > 0:
            result.append(item * 2)
    return result
"""
        tree = ast.parse(code)
        opportunities = self.optimizer._find_optimization_opportunities(tree)
        
        self.assertIsInstance(opportunities, list)
        # Should find list comprehension opportunity
        self.assertTrue(any("comprehension" in o.lower() for o in opportunities))


class TestPerformanceOptimizer(unittest.TestCase):
    """Test cases for the PerformanceOptimizer AST transformer."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.optimizer = PerformanceOptimizer()
    
    def test_visit_for_simple_loop(self):
        """Test visiting a simple for loop."""
        code = """
for i in range(10):
    print(i)
"""
        tree = ast.parse(code)
        result = self.optimizer.visit(tree)
        
        # Should return a valid AST
        self.assertIsInstance(result, ast.AST)
    
    def test_visit_list_comp(self):
        """Test visiting a list comprehension."""
        code = "[x * 2 for x in range(10)]"
        tree = ast.parse(code)
        result = self.optimizer.visit(tree)
        
        # Should return a valid AST
        self.assertIsInstance(result, ast.AST)


class TestComplexityAnalyzer(unittest.TestCase):
    """Test cases for the ComplexityAnalyzer."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.analyzer = ComplexityAnalyzer()
    
    def test_init(self):
        """Test ComplexityAnalyzer initialization."""
        self.assertEqual(self.analyzer.loop_depth, 0)
        self.assertEqual(self.analyzer.max_loop_depth, 0)
        self.assertEqual(self.analyzer.recursive_calls, 0)
        self.assertIsInstance(self.analyzer.data_structures, set)
    
    def test_visit_for_single_loop(self):
        """Test visiting a single for loop."""
        code = """
for i in range(10):
    print(i)
"""
        tree = ast.parse(code)
        self.analyzer.visit(tree)
        
        self.assertEqual(self.analyzer.max_loop_depth, 1)
        self.assertEqual(self.analyzer.get_time_complexity(), "O(n)")
    
    def test_visit_for_nested_loops(self):
        """Test visiting nested for loops."""
        code = """
for i in range(10):
    for j in range(10):
        print(i, j)
"""
        tree = ast.parse(code)
        self.analyzer.visit(tree)
        
        self.assertEqual(self.analyzer.max_loop_depth, 2)
        self.assertEqual(self.analyzer.get_time_complexity(), "O(n²)")
    
    def test_visit_while_loop(self):
        """Test visiting a while loop."""
        code = """
i = 0
while i < 10:
    print(i)
    i += 1
"""
        tree = ast.parse(code)
        self.analyzer.visit(tree)
        
        self.assertEqual(self.analyzer.max_loop_depth, 1)
        self.assertEqual(self.analyzer.get_time_complexity(), "O(n)")
    
    def test_get_time_complexity_no_loops(self):
        """Test time complexity calculation with no loops."""
        code = """
def simple_function(x):
    return x * 2
"""
        tree = ast.parse(code)
        self.analyzer.visit(tree)
        
        self.assertEqual(self.analyzer.get_time_complexity(), "O(1)")
    
    def test_get_time_complexity_triple_nested(self):
        """Test time complexity calculation with triple nested loops."""
        code = """
for i in range(n):
    for j in range(n):
        for k in range(n):
            print(i, j, k)
"""
        tree = ast.parse(code)
        self.analyzer.visit(tree)
        
        self.assertEqual(self.analyzer.max_loop_depth, 3)
        self.assertEqual(self.analyzer.get_time_complexity(), "O(n^3)")
    
    def test_get_space_complexity_simple(self):
        """Test space complexity calculation."""
        code = """
def simple_function(x):
    return x * 2
"""
        tree = ast.parse(code)
        self.analyzer.visit(tree)
        
        self.assertEqual(self.analyzer.get_space_complexity(), "O(1)")
    
    def test_get_space_complexity_with_loops(self):
        """Test space complexity calculation with loops."""
        code = """
for i in range(n):
    for j in range(n):
        print(i, j)
"""
        tree = ast.parse(code)
        self.analyzer.visit(tree)
        
        self.assertEqual(self.analyzer.get_space_complexity(), "O(n)")


class TestOptimizationResult(unittest.TestCase):
    """Test cases for the OptimizationResult dataclass."""
    
    def test_optimization_result_creation(self):
        """Test creating an OptimizationResult."""
        result = OptimizationResult(
            optimized_code="def test(): pass",
            optimizations_applied=["list_comprehension"],
            performance_improvement=0.25,
            complexity_reduction=0.1
        )
        
        self.assertEqual(result.optimized_code, "def test(): pass")
        self.assertEqual(result.optimizations_applied, ["list_comprehension"])
        self.assertEqual(result.performance_improvement, 0.25)
        self.assertEqual(result.complexity_reduction, 0.1)


class TestPerformanceAnalysis(unittest.TestCase):
    """Test cases for the PerformanceAnalysis dataclass."""
    
    def test_performance_analysis_creation(self):
        """Test creating a PerformanceAnalysis."""
        analysis = PerformanceAnalysis(
            time_complexity="O(n)",
            space_complexity="O(1)",
            bottlenecks=["nested_loops"],
            optimization_opportunities=["use_list_comprehension"]
        )
        
        self.assertEqual(analysis.time_complexity, "O(n)")
        self.assertEqual(analysis.space_complexity, "O(1)")
        self.assertEqual(analysis.bottlenecks, ["nested_loops"])
        self.assertEqual(analysis.optimization_opportunities, ["use_list_comprehension"])


class TestReadabilityImprover(unittest.TestCase):
    """Test cases for the ReadabilityImprover transformer."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.improver = ReadabilityImprover()
    
    def test_visit_function_def_without_docstring(self):
        """Test visiting function without docstring."""
        code = """
def test_function(x, y):
    return x + y
"""
        tree = ast.parse(code)
        result = self.improver.visit(tree)
        
        # Should add docstring
        func_def = result.body[0]
        self.assertIsInstance(func_def.body[0], ast.Expr)
        self.assertIsInstance(func_def.body[0].value, ast.Constant)
        self.assertIsInstance(func_def.body[0].value.value, str)
    
    def test_visit_function_def_with_docstring(self):
        """Test visiting function with existing docstring."""
        code = '''
def test_function(x, y):
    """Existing docstring."""
    return x + y
'''
        tree = ast.parse(code)
        original_body_length = len(tree.body[0].body)
        result = self.improver.visit(tree)
        
        # Should not add another docstring
        self.assertEqual(len(result.body[0].body), original_body_length)
    
    def test_visit_class_def_without_docstring(self):
        """Test visiting class without docstring."""
        code = """
class TestClass:
    def method(self):
        pass
"""
        tree = ast.parse(code)
        result = self.improver.visit(tree)
        
        # Should add docstring
        class_def = result.body[0]
        self.assertIsInstance(class_def.body[0], ast.Expr)
        self.assertIsInstance(class_def.body[0].value, ast.Constant)
        self.assertIn("TestClass", class_def.body[0].value.value)


class TestBestPracticesEnforcer(unittest.TestCase):
    """Test cases for the BestPracticesEnforcer transformer."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.enforcer = BestPracticesEnforcer()
    
    def test_visit_compare_none_equality(self):
        """Test converting == None to is None."""
        code = "x == None"
        tree = ast.parse(code, mode='eval')
        result = self.enforcer.visit(tree)
        
        # Should convert to 'is None'
        compare = result.body
        self.assertIsInstance(compare.ops[0], ast.Is)
    
    def test_visit_compare_none_inequality(self):
        """Test converting != None to is not None."""
        code = "x != None"
        tree = ast.parse(code, mode='eval')
        result = self.enforcer.visit(tree)
        
        # Should convert to 'is not None'
        compare = result.body
        self.assertIsInstance(compare.ops[0], ast.IsNot)
    
    def test_visit_function_def_parameter_validation(self):
        """Test adding parameter validation to functions."""
        code = """
def test_function(x, y):
    return x + y
"""
        tree = ast.parse(code)
        result = self.enforcer.visit(tree)
        
        # Should add parameter validation
        func_def = result.body[0]
        # Should have more statements than original (validation added)
        self.assertGreater(len(func_def.body), 1)


class TestComplexityReducer(unittest.TestCase):
    """Test cases for the ComplexityReducer transformer."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.reducer = ComplexityReducer()
    
    def test_visit_function_def_simple(self):
        """Test visiting simple function."""
        code = """
def simple_function(x):
    return x * 2
"""
        tree = ast.parse(code)
        result = self.reducer.visit(tree)
        
        # Should return valid AST
        self.assertIsInstance(result, ast.AST)
    
    def test_calculate_cyclomatic_complexity_simple(self):
        """Test calculating cyclomatic complexity for simple function."""
        code = """
def simple_function(x):
    return x * 2
"""
        tree = ast.parse(code)
        func_def = tree.body[0]
        complexity = self.reducer._calculate_cyclomatic_complexity(func_def)
        
        # Simple function should have complexity of 1
        self.assertEqual(complexity, 1)
    
    def test_calculate_cyclomatic_complexity_with_if(self):
        """Test calculating cyclomatic complexity with if statement."""
        code = """
def function_with_if(x):
    if x > 0:
        return x * 2
    return 0
"""
        tree = ast.parse(code)
        func_def = tree.body[0]
        complexity = self.reducer._calculate_cyclomatic_complexity(func_def)
        
        # Function with if should have complexity of 2
        self.assertEqual(complexity, 2)


if __name__ == "__main__":
    unittest.main()