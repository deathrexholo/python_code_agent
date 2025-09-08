"""
Code metrics collection module.

This module provides comprehensive code metrics collection including:
- Lines of code metrics
- Cyclomatic complexity
- Halstead metrics
- Function and class counts
- Import analysis
"""

import ast
import re
import logging
from typing import Dict, Any, List, Set
from collections import defaultdict


class MetricsCollector:
    """
    Collects comprehensive code quality metrics from Python source code.
    
    This class analyzes Python code to extract various metrics that indicate
    code quality, complexity, and maintainability.
    """
    
    def __init__(self):
        """Initialize the metrics collector."""
        self.logger = logging.getLogger(__name__)
    
    def collect_metrics(self, source_code: str) -> Dict[str, Any]:
        """
        Collect comprehensive code metrics from source code.
        
        Args:
            source_code: Python source code to analyze
            
        Returns:
            Dict[str, Any]: Dictionary containing all collected metrics
        """
        try:
            self.logger.info("Collecting code metrics")
            
            # Parse the source code into AST
            tree = ast.parse(source_code)
            
            # Collect different types of metrics
            metrics = {
                "lines_of_code": self._collect_loc_metrics(source_code),
                "cyclomatic_complexity": self._collect_complexity_metrics(tree),
                "halstead_metrics": self._collect_halstead_metrics(tree),
                "structure_metrics": self._collect_structure_metrics(tree),
                "import_metrics": self._collect_import_metrics(tree),
                "documentation_metrics": self._collect_documentation_metrics(tree, source_code),
                "naming_metrics": self._collect_naming_metrics(tree),
                "duplication_metrics": self._collect_duplication_metrics(source_code)
            }
            
            self.logger.debug(f"Collected {len(metrics)} metric categories")
            return metrics
            
        except SyntaxError as e:
            self.logger.error(f"Syntax error in source code: {str(e)}")
            return {"error": f"Syntax error: {str(e)}"}
        except Exception as e:
            self.logger.error(f"Failed to collect metrics: {str(e)}")
            return {"error": f"Metrics collection failed: {str(e)}"}
    
    def _collect_loc_metrics(self, source_code: str) -> Dict[str, int]:
        """
        Collect lines of code metrics.
        
        Args:
            source_code: Source code to analyze
            
        Returns:
            Dict[str, int]: Lines of code metrics
        """
        lines = source_code.split('\n')
        
        total_lines = len(lines)
        blank_lines = sum(1 for line in lines if not line.strip())
        comment_lines = sum(1 for line in lines if line.strip().startswith('#'))
        
        # Count docstring lines
        docstring_lines = 0
        in_docstring = False
        docstring_char = None
        
        for line in lines:
            stripped = line.strip()
            if not in_docstring:
                if stripped.startswith('"""') or stripped.startswith("'''"):
                    docstring_char = stripped[:3]
                    in_docstring = True
                    docstring_lines += 1
                    if stripped.count(docstring_char) >= 2:
                        in_docstring = False
            else:
                docstring_lines += 1
                if docstring_char in stripped:
                    in_docstring = False
        
        code_lines = total_lines - blank_lines - comment_lines - docstring_lines
        
        return {
            "total": total_lines,
            "code": code_lines,
            "blank": blank_lines,
            "comments": comment_lines,
            "docstrings": docstring_lines,
            "code_to_comment_ratio": code_lines / max(1, comment_lines + docstring_lines)
        }
    
    def _collect_complexity_metrics(self, tree: ast.AST) -> Dict[str, Any]:
        """
        Collect cyclomatic complexity metrics.
        
        Args:
            tree: AST of the source code
            
        Returns:
            Dict[str, Any]: Complexity metrics
        """
        complexities = []
        
        class ComplexityVisitor(ast.NodeVisitor):
            def __init__(self):
                self.complexity = 1  # Base complexity
                self.function_name = "module"
            
            def visit_FunctionDef(self, node):
                visitor = ComplexityVisitor()
                visitor.function_name = node.name
                visitor.generic_visit(node)
                complexities.append({
                    "name": node.name,
                    "complexity": visitor.complexity,
                    "line": node.lineno
                })
            
            def visit_AsyncFunctionDef(self, node):
                self.visit_FunctionDef(node)
            
            def visit_If(self, node):
                self.complexity += 1
                self.generic_visit(node)
            
            def visit_While(self, node):
                self.complexity += 1
                self.generic_visit(node)
            
            def visit_For(self, node):
                self.complexity += 1
                self.generic_visit(node)
            
            def visit_AsyncFor(self, node):
                self.complexity += 1
                self.generic_visit(node)
            
            def visit_ExceptHandler(self, node):
                self.complexity += 1
                self.generic_visit(node)
            
            def visit_With(self, node):
                self.complexity += 1
                self.generic_visit(node)
            
            def visit_AsyncWith(self, node):
                self.complexity += 1
                self.generic_visit(node)
            
            def visit_BoolOp(self, node):
                # Add complexity for each additional boolean operation
                self.complexity += len(node.values) - 1
                self.generic_visit(node)
        
        visitor = ComplexityVisitor()
        visitor.visit(tree)
        
        if not complexities:
            return {
                "average": 1.0,
                "maximum": 1,
                "minimum": 1,
                "total_functions": 0,
                "functions": []
            }
        
        complexity_values = [c["complexity"] for c in complexities]
        
        return {
            "average": sum(complexity_values) / len(complexity_values),
            "maximum": max(complexity_values),
            "minimum": min(complexity_values),
            "total_functions": len(complexities),
            "functions": complexities
        }
    
    def _collect_halstead_metrics(self, tree: ast.AST) -> Dict[str, Any]:
        """
        Collect Halstead complexity metrics.
        
        Args:
            tree: AST of the source code
            
        Returns:
            Dict[str, Any]: Halstead metrics
        """
        operators = set()
        operands = set()
        operator_count = 0
        operand_count = 0
        
        class HalsteadVisitor(ast.NodeVisitor):
            def visit_BinOp(self, node):
                nonlocal operator_count
                operators.add(type(node.op).__name__)
                operator_count += 1
                self.generic_visit(node)
            
            def visit_UnaryOp(self, node):
                nonlocal operator_count
                operators.add(type(node.op).__name__)
                operator_count += 1
                self.generic_visit(node)
            
            def visit_Compare(self, node):
                nonlocal operator_count
                for op in node.ops:
                    operators.add(type(op).__name__)
                    operator_count += 1
                self.generic_visit(node)
            
            def visit_Name(self, node):
                nonlocal operand_count
                operands.add(node.id)
                operand_count += 1
                self.generic_visit(node)
            
            def visit_Constant(self, node):
                nonlocal operand_count
                operands.add(str(node.value))
                operand_count += 1
                self.generic_visit(node)
            
            def visit_FunctionDef(self, node):
                nonlocal operator_count
                operators.add("def")
                operator_count += 1
                self.generic_visit(node)
            
            def visit_ClassDef(self, node):
                nonlocal operator_count
                operators.add("class")
                operator_count += 1
                self.generic_visit(node)
        
        visitor = HalsteadVisitor()
        visitor.visit(tree)
        
        # Calculate Halstead metrics
        n1 = len(operators)  # Number of distinct operators
        n2 = len(operands)   # Number of distinct operands
        N1 = operator_count  # Total number of operators
        N2 = operand_count   # Total number of operands
        
        vocabulary = n1 + n2
        length = N1 + N2
        
        if n2 == 0:
            volume = 0
            difficulty = 0
            effort = 0
        else:
            import math
            volume = length * math.log2(vocabulary) if vocabulary > 0 else 0
            difficulty = (n1 / 2) * (N2 / n2) if n2 > 0 else 0
            effort = difficulty * volume
        
        return {
            "vocabulary": vocabulary,
            "length": length,
            "volume": volume,
            "difficulty": difficulty,
            "effort": effort,
            "distinct_operators": n1,
            "distinct_operands": n2,
            "total_operators": N1,
            "total_operands": N2
        }
    
    def _collect_structure_metrics(self, tree: ast.AST) -> Dict[str, Any]:
        """
        Collect code structure metrics.
        
        Args:
            tree: AST of the source code
            
        Returns:
            Dict[str, Any]: Structure metrics
        """
        functions = 0
        classes = 0
        methods = 0
        nested_functions = 0
        max_nesting_depth = 0
        
        class StructureVisitor(ast.NodeVisitor):
            def __init__(self):
                self.nesting_depth = 0
                self.in_class = False
            
            def visit_FunctionDef(self, node):
                nonlocal functions, methods, nested_functions, max_nesting_depth
                
                if self.in_class:
                    methods += 1
                else:
                    functions += 1
                
                if self.nesting_depth > 0:
                    nested_functions += 1
                
                self.nesting_depth += 1
                max_nesting_depth = max(max_nesting_depth, self.nesting_depth)
                
                self.generic_visit(node)
                self.nesting_depth -= 1
            
            def visit_AsyncFunctionDef(self, node):
                self.visit_FunctionDef(node)
            
            def visit_ClassDef(self, node):
                nonlocal classes, max_nesting_depth
                classes += 1
                
                old_in_class = self.in_class
                self.in_class = True
                self.nesting_depth += 1
                max_nesting_depth = max(max_nesting_depth, self.nesting_depth)
                
                self.generic_visit(node)
                
                self.nesting_depth -= 1
                self.in_class = old_in_class
        
        visitor = StructureVisitor()
        visitor.visit(tree)
        
        return {
            "functions": functions,
            "classes": classes,
            "methods": methods,
            "nested_functions": nested_functions,
            "max_nesting_depth": max_nesting_depth,
            "total_callable_units": functions + methods
        }
    
    def _collect_import_metrics(self, tree: ast.AST) -> Dict[str, Any]:
        """
        Collect import-related metrics.
        
        Args:
            tree: AST of the source code
            
        Returns:
            Dict[str, Any]: Import metrics
        """
        imports = []
        from_imports = []
        
        class ImportVisitor(ast.NodeVisitor):
            def visit_Import(self, node):
                for alias in node.names:
                    imports.append(alias.name)
            
            def visit_ImportFrom(self, node):
                module = node.module or ""
                for alias in node.names:
                    from_imports.append(f"{module}.{alias.name}")
        
        visitor = ImportVisitor()
        visitor.visit(tree)
        
        return {
            "total_imports": len(imports) + len(from_imports),
            "direct_imports": len(imports),
            "from_imports": len(from_imports),
            "unique_modules": len(set(imports + [imp.split('.')[0] for imp in from_imports])),
            "import_list": imports + from_imports
        }
    
    def _collect_documentation_metrics(self, tree: ast.AST, source_code: str) -> Dict[str, Any]:
        """
        Collect documentation-related metrics.
        
        Args:
            tree: AST of the source code
            source_code: Original source code
            
        Returns:
            Dict[str, Any]: Documentation metrics
        """
        total_functions = 0
        documented_functions = 0
        total_classes = 0
        documented_classes = 0
        
        class DocVisitor(ast.NodeVisitor):
            def visit_FunctionDef(self, node):
                nonlocal total_functions, documented_functions
                total_functions += 1
                
                if (node.body and 
                    isinstance(node.body[0], ast.Expr) and 
                    isinstance(node.body[0].value, ast.Constant) and 
                    isinstance(node.body[0].value.value, str)):
                    documented_functions += 1
                
                self.generic_visit(node)
            
            def visit_AsyncFunctionDef(self, node):
                self.visit_FunctionDef(node)
            
            def visit_ClassDef(self, node):
                nonlocal total_classes, documented_classes
                total_classes += 1
                
                if (node.body and 
                    isinstance(node.body[0], ast.Expr) and 
                    isinstance(node.body[0].value, ast.Constant) and 
                    isinstance(node.body[0].value.value, str)):
                    documented_classes += 1
                
                self.generic_visit(node)
        
        visitor = DocVisitor()
        visitor.visit(tree)
        
        # Count comment lines
        comment_lines = len([line for line in source_code.split('\n') 
                           if line.strip().startswith('#')])
        
        function_doc_ratio = documented_functions / max(1, total_functions)
        class_doc_ratio = documented_classes / max(1, total_classes)
        
        return {
            "total_functions": total_functions,
            "documented_functions": documented_functions,
            "function_documentation_ratio": function_doc_ratio,
            "total_classes": total_classes,
            "documented_classes": documented_classes,
            "class_documentation_ratio": class_doc_ratio,
            "comment_lines": comment_lines,
            "overall_documentation_ratio": (function_doc_ratio + class_doc_ratio) / 2
        }
    
    def _collect_naming_metrics(self, tree: ast.AST) -> Dict[str, Any]:
        """
        Collect naming convention metrics.
        
        Args:
            tree: AST of the source code
            
        Returns:
            Dict[str, Any]: Naming metrics
        """
        function_names = []
        class_names = []
        variable_names = []
        
        class NamingVisitor(ast.NodeVisitor):
            def visit_FunctionDef(self, node):
                function_names.append(node.name)
                self.generic_visit(node)
            
            def visit_AsyncFunctionDef(self, node):
                function_names.append(node.name)
                self.generic_visit(node)
            
            def visit_ClassDef(self, node):
                class_names.append(node.name)
                self.generic_visit(node)
            
            def visit_Name(self, node):
                if isinstance(node.ctx, ast.Store):
                    variable_names.append(node.id)
        
        visitor = NamingVisitor()
        visitor.visit(tree)
        
        # Analyze naming conventions
        def is_snake_case(name):
            return re.match(r'^[a-z_][a-z0-9_]*$', name) is not None
        
        def is_pascal_case(name):
            return re.match(r'^[A-Z][a-zA-Z0-9]*$', name) is not None
        
        def is_camel_case(name):
            return re.match(r'^[a-z][a-zA-Z0-9]*$', name) is not None
        
        snake_case_functions = sum(1 for name in function_names if is_snake_case(name))
        pascal_case_classes = sum(1 for name in class_names if is_pascal_case(name))
        snake_case_variables = sum(1 for name in variable_names if is_snake_case(name))
        
        return {
            "total_function_names": len(function_names),
            "snake_case_functions": snake_case_functions,
            "function_naming_compliance": snake_case_functions / max(1, len(function_names)),
            "total_class_names": len(class_names),
            "pascal_case_classes": pascal_case_classes,
            "class_naming_compliance": pascal_case_classes / max(1, len(class_names)),
            "total_variable_names": len(variable_names),
            "snake_case_variables": snake_case_variables,
            "variable_naming_compliance": snake_case_variables / max(1, len(variable_names)),
            "overall_naming_compliance": (
                (snake_case_functions / max(1, len(function_names))) +
                (pascal_case_classes / max(1, len(class_names))) +
                (snake_case_variables / max(1, len(variable_names)))
            ) / 3
        }
    
    def _collect_duplication_metrics(self, source_code: str) -> Dict[str, Any]:
        """
        Collect code duplication metrics.
        
        Args:
            source_code: Source code to analyze
            
        Returns:
            Dict[str, Any]: Duplication metrics
        """
        lines = [line.strip() for line in source_code.split('\n') if line.strip()]
        
        # Count duplicate lines (simple approach)
        line_counts = defaultdict(int)
        for line in lines:
            if len(line) > 10:  # Only consider substantial lines
                line_counts[line] += 1
        
        duplicate_lines = sum(count - 1 for count in line_counts.values() if count > 1)
        duplication_ratio = duplicate_lines / max(1, len(lines))
        
        # Find repeated code blocks (simple 3-line sequences)
        block_counts = defaultdict(int)
        for i in range(len(lines) - 2):
            block = tuple(lines[i:i+3])
            if all(len(line) > 5 for line in block):
                block_counts[block] += 1
        
        duplicate_blocks = sum(1 for count in block_counts.values() if count > 1)
        
        return {
            "total_lines": len(lines),
            "duplicate_lines": duplicate_lines,
            "duplication_ratio": duplication_ratio,
            "duplicate_blocks": duplicate_blocks,
            "unique_line_ratio": 1 - duplication_ratio
        }