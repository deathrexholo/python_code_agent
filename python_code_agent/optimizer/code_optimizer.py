"""
Code optimizer for improving performance and readability.

This module contains the CodeOptimizer class implementation for analyzing
and optimizing generated Python code for better performance and maintainability.
"""

import ast
import re
from typing import Dict, List, Tuple, Set, Optional, Any
from dataclasses import dataclass

from ..exceptions import OptimizationError
from ..models import ValidationResult, Suggestion


@dataclass
class OptimizationResult:
    """Result of code optimization."""
    optimized_code: str
    optimizations_applied: List[str]
    performance_improvement: float
    complexity_reduction: float


@dataclass
class PerformanceAnalysis:
    """Analysis of code performance characteristics."""
    time_complexity: str
    space_complexity: str
    bottlenecks: List[str]
    optimization_opportunities: List[str]


class CodeOptimizer:
    """
    Optimizer for improving generated code performance and readability.
    
    This class analyzes Python code and applies various optimization techniques
    to improve performance, reduce complexity, and enhance maintainability.
    """
    
    def __init__(self):
        """Initialize the code optimizer."""
        self.optimization_rules = self._load_optimization_rules()
        self.performance_patterns = self._load_performance_patterns()
        
    def optimize_performance(self, code: str) -> str:
        """
        Optimize code for better performance.
        
        Args:
            code: The code to optimize
            
        Returns:
            str: Optimized code
            
        Raises:
            OptimizationError: If optimization fails
        """
        try:
            # Parse the code into AST
            tree = ast.parse(code)
            
            # Apply performance optimizations
            optimized_tree = self._apply_performance_optimizations(tree)
            
            # Convert back to code
            optimized_code = ast.unparse(optimized_tree)
            
            return optimized_code
            
        except SyntaxError as e:
            raise OptimizationError(
                f"Invalid Python syntax in code: {e}",
                optimization_type="performance",
                original_code=code
            )
        except Exception as e:
            raise OptimizationError(
                f"Performance optimization failed: {e}",
                optimization_type="performance",
                original_code=code
            )
    
    def analyze_algorithm_efficiency(self, code: str) -> PerformanceAnalysis:
        """
        Analyze the algorithmic efficiency of the code.
        
        Args:
            code: The code to analyze
            
        Returns:
            PerformanceAnalysis: Analysis results
            
        Raises:
            OptimizationError: If analysis fails
        """
        try:
            tree = ast.parse(code)
            
            # Analyze time and space complexity
            time_complexity = self._analyze_time_complexity(tree)
            space_complexity = self._analyze_space_complexity(tree)
            
            # Identify bottlenecks
            bottlenecks = self._identify_bottlenecks(tree)
            
            # Find optimization opportunities
            opportunities = self._find_optimization_opportunities(tree)
            
            return PerformanceAnalysis(
                time_complexity=time_complexity,
                space_complexity=space_complexity,
                bottlenecks=bottlenecks,
                optimization_opportunities=opportunities
            )
            
        except Exception as e:
            raise OptimizationError(
                f"Algorithm efficiency analysis failed: {e}",
                optimization_type="efficiency_analysis",
                original_code=code
            )
    
    def suggest_data_structure_optimizations(self, code: str) -> List[Suggestion]:
        """
        Suggest data structure optimizations for better performance.
        
        Args:
            code: The code to analyze
            
        Returns:
            List[Suggestion]: List of optimization suggestions
            
        Raises:
            OptimizationError: If analysis fails
        """
        try:
            tree = ast.parse(code)
            suggestions = []
            
            # Analyze data structure usage
            for node in ast.walk(tree):
                if isinstance(node, ast.ListComp):
                    # Suggest generator expressions for large lists
                    suggestions.append(Suggestion(
                        line_number=node.lineno,
                        message="Consider using generator expression instead of list comprehension for memory efficiency",
                        suggestion_type="data_structure",
                        priority=2
                    ))
                
                elif isinstance(node, ast.Call):
                    if isinstance(node.func, ast.Name):
                        # Suggest set operations for membership testing
                        if node.func.id == "list" and self._is_membership_test_context(node):
                            suggestions.append(Suggestion(
                                line_number=node.lineno,
                                message="Consider using set instead of list for O(1) membership testing",
                                suggestion_type="data_structure",
                                priority=1
                            ))
                        
                        # Suggest deque for frequent insertions/deletions
                        elif node.func.id == "list" and self._has_frequent_insertions(node):
                            suggestions.append(Suggestion(
                                line_number=node.lineno,
                                message="Consider using collections.deque for frequent insertions/deletions",
                                suggestion_type="data_structure",
                                priority=2
                            ))
            
            return suggestions
            
        except Exception as e:
            raise OptimizationError(
                f"Data structure optimization analysis failed: {e}",
                optimization_type="data_structure_analysis",
                original_code=code
            )
    
    def improve_readability(self, code: str) -> str:
        """
        Improve code readability and maintainability.
        
        Args:
            code: The code to improve
            
        Returns:
            str: Improved code
            
        Raises:
            OptimizationError: If improvement fails
        """
        try:
            # Parse the code into AST
            tree = ast.parse(code)
            
            # Apply readability improvements
            improved_tree = self._apply_readability_improvements(tree)
            
            # Convert back to code
            improved_code = ast.unparse(improved_tree)
            
            # Apply string-based improvements
            improved_code = self._apply_string_readability_improvements(improved_code)
            
            return improved_code
            
        except SyntaxError as e:
            raise OptimizationError(
                f"Invalid Python syntax in code: {e}",
                optimization_type="readability",
                original_code=code
            )
        except Exception as e:
            raise OptimizationError(
                f"Readability improvement failed: {e}",
                optimization_type="readability",
                original_code=code
            )
    
    def apply_best_practices(self, code: str) -> str:
        """
        Apply coding best practices to the code.
        
        Args:
            code: The code to improve
            
        Returns:
            str: Code with best practices applied
            
        Raises:
            OptimizationError: If application fails
        """
        try:
            # Parse the code into AST
            tree = ast.parse(code)
            
            # Apply best practices
            improved_tree = self._apply_best_practices_ast(tree)
            
            # Convert back to code
            improved_code = ast.unparse(improved_tree)
            
            # Apply PEP 8 style improvements
            improved_code = self._apply_pep8_style(improved_code)
            
            # Apply naming convention improvements
            improved_code = self._apply_naming_conventions(improved_code)
            
            return improved_code
            
        except SyntaxError as e:
            raise OptimizationError(
                f"Invalid Python syntax in code: {e}",
                optimization_type="best_practices",
                original_code=code
            )
        except Exception as e:
            raise OptimizationError(
                f"Best practices application failed: {e}",
                optimization_type="best_practices",
                original_code=code
            )
    
    def reduce_code_complexity(self, code: str) -> str:
        """
        Reduce code complexity by breaking down complex functions.
        
        Args:
            code: The code to simplify
            
        Returns:
            str: Code with reduced complexity
            
        Raises:
            OptimizationError: If complexity reduction fails
        """
        try:
            tree = ast.parse(code)
            
            # Apply complexity reduction
            simplified_tree = self._reduce_complexity_ast(tree)
            
            # Convert back to code
            simplified_code = ast.unparse(simplified_tree)
            
            return simplified_code
            
        except Exception as e:
            raise OptimizationError(
                f"Complexity reduction failed: {e}",
                optimization_type="complexity_reduction",
                original_code=code
            )
    
    def enforce_pep8_style(self, code: str) -> str:
        """
        Enforce PEP 8 style guidelines on the code.
        
        Args:
            code: The code to style
            
        Returns:
            str: PEP 8 compliant code
            
        Raises:
            OptimizationError: If style enforcement fails
        """
        try:
            # Apply PEP 8 formatting
            styled_code = self._apply_pep8_style(code)
            
            return styled_code
            
        except Exception as e:
            raise OptimizationError(
                f"PEP 8 style enforcement failed: {e}",
                optimization_type="pep8_style",
                original_code=code
            )
    
    def _load_optimization_rules(self) -> Dict[str, Any]:
        """Load optimization rules and patterns."""
        return {
            "loop_optimizations": [
                "list_comprehension_over_loop",
                "generator_over_list_comprehension",
                "enumerate_over_range_len",
                "zip_over_index_access"
            ],
            "data_structure_optimizations": [
                "set_for_membership",
                "deque_for_insertions",
                "dict_get_over_key_check",
                "defaultdict_over_setdefault"
            ],
            "function_optimizations": [
                "cache_expensive_calls",
                "avoid_global_lookups",
                "use_local_variables",
                "minimize_attribute_access"
            ]
        }
    
    def _load_performance_patterns(self) -> Dict[str, str]:
        """Load performance anti-patterns and their solutions."""
        return {
            "nested_loops": "Consider using more efficient algorithms or data structures",
            "repeated_calculations": "Cache results or move calculations outside loops",
            "inefficient_string_concat": "Use join() for multiple string concatenations",
            "unnecessary_list_creation": "Use generators or iterators when possible",
            "global_variable_access": "Use local variables to avoid global lookups"
        }
    
    def _apply_performance_optimizations(self, tree: ast.AST) -> ast.AST:
        """Apply performance optimizations to the AST."""
        # Create a transformer to modify the AST
        transformer = PerformanceOptimizer()
        return transformer.visit(tree)
    
    def _analyze_time_complexity(self, tree: ast.AST) -> str:
        """Analyze the time complexity of the code."""
        complexity_analyzer = ComplexityAnalyzer()
        complexity_analyzer.visit(tree)
        return complexity_analyzer.get_time_complexity()
    
    def _analyze_space_complexity(self, tree: ast.AST) -> str:
        """Analyze the space complexity of the code."""
        complexity_analyzer = ComplexityAnalyzer()
        complexity_analyzer.visit(tree)
        return complexity_analyzer.get_space_complexity()
    
    def _identify_bottlenecks(self, tree: ast.AST) -> List[str]:
        """Identify performance bottlenecks in the code."""
        bottlenecks = []
        
        for node in ast.walk(tree):
            # Check for nested loops
            if isinstance(node, (ast.For, ast.While)):
                if self._has_nested_loops(node):
                    bottlenecks.append(f"Nested loops at line {node.lineno}")
            
            # Check for inefficient string operations
            elif isinstance(node, ast.BinOp) and isinstance(node.op, ast.Add):
                if self._is_string_concatenation(node):
                    bottlenecks.append(f"String concatenation in loop at line {node.lineno}")
            
            # Check for repeated function calls
            elif isinstance(node, ast.Call):
                if self._is_repeated_expensive_call(node):
                    bottlenecks.append(f"Repeated expensive call at line {node.lineno}")
        
        return bottlenecks
    
    def _find_optimization_opportunities(self, tree: ast.AST) -> List[str]:
        """Find optimization opportunities in the code."""
        opportunities = []
        
        for node in ast.walk(tree):
            # List comprehension opportunities
            if isinstance(node, ast.For):
                if self._can_use_list_comprehension(node):
                    opportunities.append(f"Use list comprehension at line {node.lineno}")
            
            # Generator expression opportunities
            elif isinstance(node, ast.ListComp):
                if self._should_use_generator(node):
                    opportunities.append(f"Use generator expression at line {node.lineno}")
            
            # Set membership opportunities
            elif isinstance(node, ast.Compare):
                if self._can_use_set_membership(node):
                    opportunities.append(f"Use set for membership test at line {node.lineno}")
        
        return opportunities
    
    def _is_membership_test_context(self, node: ast.Call) -> bool:
        """Check if a list is used in membership testing context."""
        # This is a simplified check - in practice, would need more sophisticated analysis
        return False
    
    def _has_frequent_insertions(self, node: ast.Call) -> bool:
        """Check if a list has frequent insertions/deletions."""
        # This is a simplified check - in practice, would need more sophisticated analysis
        return False
    
    def _has_nested_loops(self, node: ast.AST) -> bool:
        """Check if a loop contains nested loops."""
        for child in ast.walk(node):
            if child != node and isinstance(child, (ast.For, ast.While)):
                return True
        return False
    
    def _is_string_concatenation(self, node: ast.BinOp) -> bool:
        """Check if a binary operation is string concatenation."""
        # Simplified check - would need type analysis in practice
        return isinstance(node.op, ast.Add)
    
    def _is_repeated_expensive_call(self, node: ast.Call) -> bool:
        """Check if a function call is expensive and repeated."""
        # Simplified check - would need call analysis in practice
        return False
    
    def _can_use_list_comprehension(self, node: ast.For) -> bool:
        """Check if a for loop can be converted to list comprehension."""
        # Check if loop has single statement that appends to a list
        if len(node.body) == 1:
            stmt = node.body[0]
            if isinstance(stmt, ast.Expr) and isinstance(stmt.value, ast.Call):
                call = stmt.value
                if (isinstance(call.func, ast.Attribute) and 
                    call.func.attr == "append"):
                    return True
            elif isinstance(stmt, ast.If):
                # Check if the if statement contains an append
                if len(stmt.body) == 1 and isinstance(stmt.body[0], ast.Expr):
                    if isinstance(stmt.body[0].value, ast.Call):
                        call = stmt.body[0].value
                        if (isinstance(call.func, ast.Attribute) and 
                            call.func.attr == "append"):
                            return True
        return False
    
    def _should_use_generator(self, node: ast.ListComp) -> bool:
        """Check if a list comprehension should be a generator expression."""
        # Simplified check - would need usage analysis
        return True
    
    def _can_use_set_membership(self, node: ast.Compare) -> bool:
        """Check if a comparison can use set membership."""
        return any(isinstance(op, ast.In) for op in node.ops)
    
    def _apply_readability_improvements(self, tree: ast.AST) -> ast.AST:
        """Apply readability improvements to the AST."""
        transformer = ReadabilityImprover()
        return transformer.visit(tree)
    
    def _apply_string_readability_improvements(self, code: str) -> str:
        """Apply string-based readability improvements."""
        lines = code.split('\n')
        improved_lines = []
        
        for line in lines:
            # Add spacing around operators
            line = self._add_operator_spacing(line)
            
            # Improve string formatting
            line = self._improve_string_formatting(line)
            
            improved_lines.append(line)
        
        return '\n'.join(improved_lines)
    
    def _apply_best_practices_ast(self, tree: ast.AST) -> ast.AST:
        """Apply best practices to the AST."""
        transformer = BestPracticesEnforcer()
        return transformer.visit(tree)
    
    def _apply_pep8_style(self, code: str) -> str:
        """Apply PEP 8 style guidelines."""
        lines = code.split('\n')
        styled_lines = []
        
        for line in lines:
            # Add spacing around operators
            line = self._add_operator_spacing(line)
            
            # Fix line length (simplified)
            if len(line) > 79:
                line = self._break_long_line(line)
            
            # Fix indentation (simplified)
            line = self._fix_indentation(line)
            
            # Fix spacing
            line = self._fix_spacing(line)
            
            styled_lines.append(line)
        
        return '\n'.join(styled_lines)
    
    def _apply_naming_conventions(self, code: str) -> str:
        """Apply Python naming conventions."""
        # This would need more sophisticated analysis in practice
        # For now, just return the code as-is
        return code
    
    def _reduce_complexity_ast(self, tree: ast.AST) -> ast.AST:
        """Reduce complexity in the AST."""
        transformer = ComplexityReducer()
        return transformer.visit(tree)
    
    def _add_operator_spacing(self, line: str) -> str:
        """Add proper spacing around operators."""
        # Simple regex-based spacing improvements
        # Handle arithmetic operators
        line = re.sub(r'(\w)\+(\w)', r'\1 + \2', line)
        line = re.sub(r'(\w)-(\w)', r'\1 - \2', line)
        line = re.sub(r'(\w)\*(\w)', r'\1 * \2', line)
        line = re.sub(r'(\w)/(\w)', r'\1 / \2', line)
        line = re.sub(r'(\w)%(\w)', r'\1 % \2', line)
        
        # Handle comparison operators
        line = re.sub(r'(\w)==(\w)', r'\1 == \2', line)
        line = re.sub(r'(\w)!=(\w)', r'\1 != \2', line)
        line = re.sub(r'(\w)<=(\w)', r'\1 <= \2', line)
        line = re.sub(r'(\w)>=(\w)', r'\1 >= \2', line)
        line = re.sub(r'(\w)<(\w)', r'\1 < \2', line)
        line = re.sub(r'(\w)>(\w)', r'\1 > \2', line)
        
        # Handle assignment operators (but avoid function parameter defaults)
        if '=' in line and 'def ' not in line:
            line = re.sub(r'(\w)=(\w)', r'\1 = \2', line)
        
        return line
    
    def _improve_string_formatting(self, line: str) -> str:
        """Improve string formatting."""
        # Convert old-style string formatting to f-strings where possible
        # This is a simplified implementation
        return line
    
    def _break_long_line(self, line: str) -> str:
        """Break long lines according to PEP 8."""
        # Simplified line breaking - in practice would need more sophisticated logic
        if len(line) <= 79:
            return line
        
        # Try to break at logical points
        if ',' in line:
            # Break at commas
            parts = line.split(',')
            if len(parts) > 1:
                indent = len(line) - len(line.lstrip())
                result = parts[0] + ','
                for part in parts[1:]:
                    result += '\n' + ' ' * (indent + 4) + part.strip()
                return result
        
        return line
    
    def _fix_indentation(self, line: str) -> str:
        """Fix indentation to use 4 spaces."""
        # Convert tabs to spaces
        line = line.expandtabs(4)
        
        # Ensure consistent indentation
        stripped = line.lstrip()
        if stripped:
            indent_level = (len(line) - len(stripped)) // 4
            return '    ' * indent_level + stripped
        
        return line
    
    def _fix_spacing(self, line: str) -> str:
        """Fix spacing issues."""
        # Remove trailing whitespace
        line = line.rstrip()
        
        # Fix spacing after commas
        line = re.sub(r',([^\s])', r', \1', line)
        
        # Fix spacing after colons
        line = re.sub(r':([^\s])', r': \1', line)
        
        return line


class PerformanceOptimizer(ast.NodeTransformer):
    """AST transformer for applying performance optimizations."""
    
    def visit_For(self, node: ast.For) -> ast.AST:
        """Optimize for loops."""
        # Convert simple loops to list comprehensions where appropriate
        if (len(node.body) == 1 and 
            isinstance(node.body[0], ast.Expr) and
            isinstance(node.body[0].value, ast.Call)):
            
            # Check if it's an append operation
            call = node.body[0].value
            if (isinstance(call.func, ast.Attribute) and 
                call.func.attr == "append"):
                
                # Convert to list comprehension
                # This is a simplified transformation
                pass
        
        return self.generic_visit(node)
    
    def visit_ListComp(self, node: ast.ListComp) -> ast.AST:
        """Optimize list comprehensions."""
        # Convert to generator expression if appropriate
        # This would need context analysis to determine if generator is better
        return self.generic_visit(node)


class ReadabilityImprover(ast.NodeTransformer):
    """AST transformer for improving code readability."""
    
    def visit_FunctionDef(self, node: ast.FunctionDef) -> ast.AST:
        """Improve function definitions for readability."""
        # Ensure functions have docstrings
        if not self._has_docstring(node):
            docstring = self._generate_basic_docstring(node)
            node.body.insert(0, ast.Expr(value=ast.Constant(value=docstring)))
        
        return self.generic_visit(node)
    
    def visit_ClassDef(self, node: ast.ClassDef) -> ast.AST:
        """Improve class definitions for readability."""
        # Ensure classes have docstrings
        if not self._has_docstring(node):
            docstring = f"Class {node.name}."
            node.body.insert(0, ast.Expr(value=ast.Constant(value=docstring)))
        
        return self.generic_visit(node)
    
    def visit_If(self, node: ast.If) -> ast.AST:
        """Improve if statements for readability."""
        # Simplify complex conditions
        if isinstance(node.test, ast.BoolOp):
            # Break down complex boolean expressions
            pass
        
        return self.generic_visit(node)
    
    def _has_docstring(self, node: ast.AST) -> bool:
        """Check if a function or class has a docstring."""
        if (node.body and 
            isinstance(node.body[0], ast.Expr) and 
            isinstance(node.body[0].value, ast.Constant) and
            isinstance(node.body[0].value.value, str)):
            return True
        return False
    
    def _generate_basic_docstring(self, node: ast.FunctionDef) -> str:
        """Generate a basic docstring for a function."""
        if node.args.args:
            params = ", ".join(arg.arg for arg in node.args.args)
            return f"Function {node.name}.\n\nArgs:\n    {params}: Parameters"
        else:
            return f"Function {node.name}."


class BestPracticesEnforcer(ast.NodeTransformer):
    """AST transformer for enforcing coding best practices."""
    
    def visit_FunctionDef(self, node: ast.FunctionDef) -> ast.AST:
        """Enforce best practices for function definitions."""
        # Add type hints if missing (simplified)
        # In practice, this would need more sophisticated type inference
        
        # Ensure proper parameter validation
        if node.args.args:
            validation_stmts = self._generate_parameter_validation(node)
            # Insert validation at the beginning of function body
            for i, stmt in enumerate(validation_stmts):
                node.body.insert(i, stmt)
        
        return self.generic_visit(node)
    
    def visit_Compare(self, node: ast.Compare) -> ast.AST:
        """Improve comparison operations."""
        # Convert 'x == None' to 'x is None'
        if (len(node.ops) == 1 and 
            isinstance(node.ops[0], ast.Eq) and
            len(node.comparators) == 1 and
            isinstance(node.comparators[0], ast.Constant) and
            node.comparators[0].value is None):
            
            node.ops[0] = ast.Is()
        
        # Convert 'x != None' to 'x is not None'
        elif (len(node.ops) == 1 and 
              isinstance(node.ops[0], ast.NotEq) and
              len(node.comparators) == 1 and
              isinstance(node.comparators[0], ast.Constant) and
              node.comparators[0].value is None):
            
            node.ops[0] = ast.IsNot()
        
        return self.generic_visit(node)
    
    def visit_Call(self, node: ast.Call) -> ast.AST:
        """Improve function calls."""
        # Convert len(x) == 0 to not x (for appropriate types)
        # This is a simplified check
        return self.generic_visit(node)
    
    def _generate_parameter_validation(self, node: ast.FunctionDef) -> List[ast.AST]:
        """Generate parameter validation statements."""
        validation_stmts = []
        
        for arg in node.args.args:
            # Skip 'self' parameter
            if arg.arg == 'self':
                continue
            
            # Generate basic None check
            if_stmt = ast.If(
                test=ast.Compare(
                    left=ast.Name(id=arg.arg, ctx=ast.Load()),
                    ops=[ast.Is()],
                    comparators=[ast.Constant(value=None)]
                ),
                body=[
                    ast.Raise(
                        exc=ast.Call(
                            func=ast.Name(id='ValueError', ctx=ast.Load()),
                            args=[ast.Constant(value=f"Parameter '{arg.arg}' cannot be None")],
                            keywords=[]
                        )
                    )
                ],
                orelse=[]
            )
            validation_stmts.append(if_stmt)
        
        return validation_stmts


class ComplexityReducer(ast.NodeTransformer):
    """AST transformer for reducing code complexity."""
    
    def visit_FunctionDef(self, node: ast.FunctionDef) -> ast.AST:
        """Reduce function complexity."""
        # Check if function is too complex and needs to be broken down
        complexity = self._calculate_cyclomatic_complexity(node)
        
        if complexity > 10:  # Arbitrary threshold
            # In practice, would extract methods or refactor
            pass
        
        return self.generic_visit(node)
    
    def visit_If(self, node: ast.If) -> ast.AST:
        """Simplify complex if statements."""
        # Convert nested if statements to elif where appropriate
        if (node.orelse and 
            len(node.orelse) == 1 and 
            isinstance(node.orelse[0], ast.If)):
            
            # This could be converted to elif
            pass
        
        return self.generic_visit(node)
    
    def _calculate_cyclomatic_complexity(self, node: ast.FunctionDef) -> int:
        """Calculate cyclomatic complexity of a function."""
        complexity = 1  # Base complexity
        
        for child in ast.walk(node):
            if isinstance(child, (ast.If, ast.While, ast.For, ast.ExceptHandler)):
                complexity += 1
            elif isinstance(child, ast.BoolOp):
                complexity += len(child.values) - 1
        
        return complexity


class ComplexityAnalyzer(ast.NodeVisitor):
    """Analyzer for determining algorithmic complexity."""
    
    def __init__(self):
        self.loop_depth = 0
        self.max_loop_depth = 0
        self.recursive_calls = 0
        self.data_structures = set()
    
    def visit_For(self, node: ast.For):
        """Visit for loops to track nesting depth."""
        self.loop_depth += 1
        self.max_loop_depth = max(self.max_loop_depth, self.loop_depth)
        self.generic_visit(node)
        self.loop_depth -= 1
    
    def visit_While(self, node: ast.While):
        """Visit while loops to track nesting depth."""
        self.loop_depth += 1
        self.max_loop_depth = max(self.max_loop_depth, self.loop_depth)
        self.generic_visit(node)
        self.loop_depth -= 1
    
    def visit_Call(self, node: ast.Call):
        """Visit function calls to detect recursion."""
        if isinstance(node.func, ast.Name):
            # Simplified recursion detection
            pass
        self.generic_visit(node)
    
    def get_time_complexity(self) -> str:
        """Get the estimated time complexity."""
        if self.max_loop_depth == 0:
            return "O(1)"
        elif self.max_loop_depth == 1:
            return "O(n)"
        elif self.max_loop_depth == 2:
            return "O(n²)"
        else:
            return f"O(n^{self.max_loop_depth})"
    
    def get_space_complexity(self) -> str:
        """Get the estimated space complexity."""
        # Simplified space complexity analysis
        if self.max_loop_depth <= 1:
            return "O(1)"
        else:
            return "O(n)"