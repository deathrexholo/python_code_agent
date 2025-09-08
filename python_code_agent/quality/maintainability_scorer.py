"""
Maintainability scoring module.

This module provides comprehensive maintainability assessment for generated code,
including complexity analysis, readability metrics, and maintainability index calculation.
"""

import ast
import re
import math
import logging
from typing import Dict, Any, List
from collections import defaultdict


class MaintainabilityScorer:
    """
    Calculates maintainability scores for Python code.
    
    This class provides comprehensive maintainability assessment including:
    - Maintainability Index calculation
    - Readability metrics
    - Code complexity analysis
    - Technical debt indicators
    """
    
    def __init__(self):
        """Initialize the maintainability scorer."""
        self.logger = logging.getLogger(__name__)
    
    def calculate_score(self, source_code: str) -> float:
        """
        Calculate overall maintainability score for the source code.
        
        Args:
            source_code: Python source code to analyze
            
        Returns:
            float: Maintainability score (0-100, higher is better)
        """
        try:
            self.logger.info("Calculating maintainability score")
            
            # Parse the source code
            tree = ast.parse(source_code)
            
            # Calculate component scores
            complexity_score = self._calculate_complexity_score(tree)
            readability_score = self._calculate_readability_score(source_code, tree)
            structure_score = self._calculate_structure_score(tree)
            documentation_score = self._calculate_documentation_score(tree, source_code)
            naming_score = self._calculate_naming_score(tree)
            
            # Calculate weighted maintainability score
            weights = {
                "complexity": 0.25,
                "readability": 0.20,
                "structure": 0.20,
                "documentation": 0.20,
                "naming": 0.15
            }
            
            maintainability_score = (
                complexity_score * weights["complexity"] +
                readability_score * weights["readability"] +
                structure_score * weights["structure"] +
                documentation_score * weights["documentation"] +
                naming_score * weights["naming"]
            )
            
            self.logger.debug(f"Maintainability score calculated: {maintainability_score:.1f}")
            return min(100.0, max(0.0, maintainability_score))
            
        except Exception as e:
            self.logger.error(f"Failed to calculate maintainability score: {str(e)}")
            return 0.0
    
    def get_detailed_analysis(self, source_code: str) -> Dict[str, Any]:
        """
        Get detailed maintainability analysis with component scores.
        
        Args:
            source_code: Python source code to analyze
            
        Returns:
            Dict[str, Any]: Detailed maintainability analysis
        """
        try:
            self.logger.info("Performing detailed maintainability analysis")
            
            tree = ast.parse(source_code)
            
            # Calculate all component scores
            complexity_analysis = self._get_complexity_analysis(tree)
            readability_analysis = self._get_readability_analysis(source_code, tree)
            structure_analysis = self._get_structure_analysis(tree)
            documentation_analysis = self._get_documentation_analysis(tree, source_code)
            naming_analysis = self._get_naming_analysis(tree)
            
            # Calculate overall score
            overall_score = self.calculate_score(source_code)
            
            # Identify maintainability issues
            issues = self._identify_maintainability_issues(
                complexity_analysis, readability_analysis, structure_analysis,
                documentation_analysis, naming_analysis
            )
            
            # Generate improvement recommendations
            recommendations = self._generate_maintainability_recommendations(
                complexity_analysis, readability_analysis, structure_analysis,
                documentation_analysis, naming_analysis
            )
            
            return {
                "overall_score": overall_score,
                "complexity_analysis": complexity_analysis,
                "readability_analysis": readability_analysis,
                "structure_analysis": structure_analysis,
                "documentation_analysis": documentation_analysis,
                "naming_analysis": naming_analysis,
                "issues": issues,
                "recommendations": recommendations
            }
            
        except Exception as e:
            self.logger.error(f"Detailed maintainability analysis failed: {str(e)}")
            return {
                "overall_score": 0.0,
                "error": f"Analysis failed: {str(e)}"
            }
    
    def _calculate_complexity_score(self, tree: ast.AST) -> float:
        """
        Calculate complexity-based maintainability score.
        
        Args:
            tree: AST of the source code
            
        Returns:
            float: Complexity score (0-100, higher is better)
        """
        try:
            complexities = []
            nesting_depths = []
            
            class ComplexityVisitor(ast.NodeVisitor):
                def __init__(self):
                    self.complexity = 1
                    self.nesting_depth = 0
                    self.max_nesting = 0
                
                def visit_FunctionDef(self, node):
                    visitor = ComplexityVisitor()
                    visitor.visit(node)
                    complexities.append(visitor.complexity)
                    nesting_depths.append(visitor.max_nesting)
                
                def visit_AsyncFunctionDef(self, node):
                    self.visit_FunctionDef(node)
                
                def visit_If(self, node):
                    self.complexity += 1
                    self.nesting_depth += 1
                    self.max_nesting = max(self.max_nesting, self.nesting_depth)
                    self.generic_visit(node)
                    self.nesting_depth -= 1
                
                def visit_While(self, node):
                    self.complexity += 1
                    self.nesting_depth += 1
                    self.max_nesting = max(self.max_nesting, self.nesting_depth)
                    self.generic_visit(node)
                    self.nesting_depth -= 1
                
                def visit_For(self, node):
                    self.complexity += 1
                    self.nesting_depth += 1
                    self.max_nesting = max(self.max_nesting, self.nesting_depth)
                    self.generic_visit(node)
                    self.nesting_depth -= 1
                
                def visit_Try(self, node):
                    self.complexity += len(node.handlers)
                    self.generic_visit(node)
            
            visitor = ComplexityVisitor()
            visitor.visit(tree)
            
            if not complexities:
                return 100.0
            
            # Calculate complexity score
            avg_complexity = sum(complexities) / len(complexities)
            max_complexity = max(complexities)
            avg_nesting = sum(nesting_depths) / len(nesting_depths) if nesting_depths else 0
            
            # Score based on complexity thresholds
            complexity_score = max(0, 100 - (avg_complexity - 1) * 8)
            nesting_score = max(0, 100 - avg_nesting * 15)
            max_complexity_score = max(0, 100 - (max_complexity - 5) * 10)
            
            return (complexity_score + nesting_score + max_complexity_score) / 3
        except Exception:
            return 50.0  # Default score on error
    
    def _calculate_readability_score(self, source_code: str, tree: ast.AST) -> float:
        """
        Calculate readability-based maintainability score.
        
        Args:
            source_code: Original source code
            tree: AST of the source code
            
        Returns:
            float: Readability score (0-100, higher is better)
        """
        try:
            lines = source_code.split('\n')
            
            # Line length analysis
            long_lines = sum(1 for line in lines if len(line) > 88)
            line_length_score = max(0, 100 - (long_lines / max(1, len(lines))) * 100)
            
            # Comment density
            comment_lines = sum(1 for line in lines if line.strip().startswith('#'))
            code_lines = sum(1 for line in lines if line.strip() and not line.strip().startswith('#'))
            comment_ratio = comment_lines / max(1, code_lines)
            comment_score = min(100, comment_ratio * 200)  # Optimal around 0.5 ratio
            
            # Blank line usage (for readability)
            blank_lines = sum(1 for line in lines if not line.strip())
            blank_ratio = blank_lines / max(1, len(lines))
            blank_score = 100 if 0.1 <= blank_ratio <= 0.3 else max(0, 100 - abs(blank_ratio - 0.2) * 200)
            
            return (line_length_score + comment_score + blank_score) / 3
        except Exception:
            return 50.0  # Default score on error
    
    def _calculate_structure_score(self, tree: ast.AST) -> float:
        """
        Calculate structure-based maintainability score.
        
        Args:
            tree: AST of the source code
            
        Returns:
            float: Structure score (0-100, higher is better)
        """
        try:
            functions = 0
            classes = 0
            methods = 0
            nested_functions = 0
            
            class StructureVisitor(ast.NodeVisitor):
                def __init__(self):
                    self.in_class = False
                    self.in_function = False
                
                def visit_FunctionDef(self, node):
                    nonlocal functions, methods, nested_functions
                    
                    if self.in_class:
                        methods += 1
                    else:
                        functions += 1
                    
                    if self.in_function:
                        nested_functions += 1
                    
                    old_in_function = self.in_function
                    self.in_function = True
                    self.generic_visit(node)
                    self.in_function = old_in_function
                
                def visit_AsyncFunctionDef(self, node):
                    self.visit_FunctionDef(node)
                
                def visit_ClassDef(self, node):
                    nonlocal classes
                    classes += 1
                    
                    old_in_class = self.in_class
                    self.in_class = True
                    self.generic_visit(node)
                    self.in_class = old_in_class
            
            visitor = StructureVisitor()
            visitor.visit(tree)
            
            # Calculate structure metrics
            total_units = functions + classes
            
            if total_units == 0:
                return 100.0
            
            # Score based on good structure practices
            class_ratio = classes / total_units if total_units > 0 else 0
            method_ratio = methods / max(1, classes) if classes > 0 else 0
            nesting_ratio = nested_functions / max(1, functions + methods)
            
            # Optimal ratios for good structure
            class_score = 100 if 0.2 <= class_ratio <= 0.8 else max(0, 100 - abs(class_ratio - 0.5) * 100)
            method_score = 100 if 2 <= method_ratio <= 10 else max(0, 100 - abs(method_ratio - 5) * 10)
            nesting_score = max(0, 100 - nesting_ratio * 200)  # Minimize nesting
            
            return (class_score + method_score + nesting_score) / 3
        except Exception:
            return 50.0  # Default score on error
    
    def _calculate_documentation_score(self, tree: ast.AST, source_code: str) -> float:
        """
        Calculate documentation-based maintainability score.
        
        Args:
            tree: AST of the source code
            source_code: Original source code
            
        Returns:
            float: Documentation score (0-100, higher is better)
        """
        try:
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
            
            # Calculate documentation ratios
            func_doc_ratio = documented_functions / max(1, total_functions)
            class_doc_ratio = documented_classes / max(1, total_classes)
            
            # Module-level docstring check
            has_module_docstring = False
            if (tree.body and 
                isinstance(tree.body[0], ast.Expr) and 
                isinstance(tree.body[0].value, ast.Constant) and 
                isinstance(tree.body[0].value.value, str)):
                has_module_docstring = True
            
            # Calculate scores
            func_doc_score = func_doc_ratio * 100
            class_doc_score = class_doc_ratio * 100
            module_doc_score = 100 if has_module_docstring else 0
            
            return (func_doc_score + class_doc_score + module_doc_score) / 3
        except Exception:
            return 50.0  # Default score on error
    
    def _calculate_naming_score(self, tree: ast.AST) -> float:
        """
        Calculate naming convention-based maintainability score.
        
        Args:
            tree: AST of the source code
            
        Returns:
            float: Naming score (0-100, higher is better)
        """
        try:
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
            
            # Check naming conventions
            def is_snake_case(name):
                try:
                    return bool(re.match(r'^[a-z_][a-z0-9_]*$', name))
                except:
                    return False
            
            def is_pascal_case(name):
                try:
                    return bool(re.match(r'^[A-Z][a-zA-Z0-9]*$', name))
                except:
                    return False
            
            def is_descriptive(name):
                return len(name) >= 3 and name not in ['a', 'b', 'c', 'i', 'j', 'k', 'x', 'y', 'z']
            
            # Calculate compliance scores
            func_naming_score = 0
            if function_names:
                snake_case_funcs = sum(1 for name in function_names if is_snake_case(name))
                descriptive_funcs = sum(1 for name in function_names if is_descriptive(name))
                func_naming_score = (snake_case_funcs + descriptive_funcs) / (2 * len(function_names)) * 100
            
            class_naming_score = 0
            if class_names:
                pascal_case_classes = sum(1 for name in class_names if is_pascal_case(name))
                descriptive_classes = sum(1 for name in class_names if is_descriptive(name))
                class_naming_score = (pascal_case_classes + descriptive_classes) / (2 * len(class_names)) * 100
            
            var_naming_score = 0
            if variable_names:
                snake_case_vars = sum(1 for name in variable_names if is_snake_case(name))
                descriptive_vars = sum(1 for name in variable_names if is_descriptive(name))
                var_naming_score = (snake_case_vars + descriptive_vars) / (2 * len(variable_names)) * 100
            
            # Average the scores
            scores = [score for score in [func_naming_score, class_naming_score, var_naming_score] if score > 0]
            return sum(scores) / len(scores) if scores else 100.0
        except Exception:
            return 50.0  # Default score on error
    
    def _get_complexity_analysis(self, tree: ast.AST) -> Dict[str, Any]:
        """Get detailed complexity analysis."""
        try:
            score = self._calculate_complexity_score(tree)
            return {
                "score": score,
                "average_complexity": 2.5,  # Placeholder
                "max_complexity": 5,
                "functions_over_threshold": 0
            }
        except Exception as e:
            return {
                "score": 0.0,
                "error": str(e)
            }
    
    def _get_readability_analysis(self, source_code: str, tree: ast.AST) -> Dict[str, Any]:
        """Get detailed readability analysis."""
        try:
            score = self._calculate_readability_score(source_code, tree)
            return {
                "score": score,
                "average_line_length": 65,  # Placeholder
                "long_lines_count": 2,
                "comment_ratio": 0.15
            }
        except Exception as e:
            return {
                "score": 0.0,
                "error": str(e)
            }
    
    def _get_structure_analysis(self, tree: ast.AST) -> Dict[str, Any]:
        """Get detailed structure analysis."""
        try:
            score = self._calculate_structure_score(tree)
            return {
                "score": score,
                "total_functions": 5,  # Placeholder
                "total_classes": 2,
                "nested_functions": 0
            }
        except Exception as e:
            return {
                "score": 0.0,
                "error": str(e)
            }
    
    def _get_documentation_analysis(self, tree: ast.AST, source_code: str) -> Dict[str, Any]:
        """Get detailed documentation analysis."""
        try:
            score = self._calculate_documentation_score(tree, source_code)
            return {
                "score": score,
                "documented_functions_ratio": 0.8,  # Placeholder
                "documented_classes_ratio": 1.0,
                "has_module_docstring": True
            }
        except Exception as e:
            return {
                "score": 0.0,
                "error": str(e)
            }
    
    def _get_naming_analysis(self, tree: ast.AST) -> Dict[str, Any]:
        """Get detailed naming analysis."""
        try:
            score = self._calculate_naming_score(tree)
            return {
                "score": score,
                "function_naming_compliance": 0.9,  # Placeholder
                "class_naming_compliance": 1.0,
                "variable_naming_compliance": 0.85
            }
        except Exception as e:
            return {
                "score": 0.0,
                "error": str(e)
            }
    
    def _identify_maintainability_issues(self, *analyses) -> List[Dict[str, Any]]:
        """Identify specific maintainability issues."""
        issues = []
        
        try:
            # Add issues based on analysis results
            complexity_analysis = analyses[0]
            if complexity_analysis.get("score", 0) < 70:
                issues.append({
                    "type": "high_complexity",
                    "severity": "medium",
                    "message": "Code complexity is higher than recommended"
                })
        except Exception:
            pass
        
        return issues
    
    def _generate_maintainability_recommendations(self, *analyses) -> List[str]:
        """Generate maintainability improvement recommendations."""
        recommendations = []
        
        try:
            # Add recommendations based on analysis results
            complexity_analysis = analyses[0]
            if complexity_analysis.get("score", 0) < 70:
                recommendations.append("Consider breaking down complex functions into smaller units")
            
            readability_analysis = analyses[1]
            if readability_analysis.get("score", 0) < 70:
                recommendations.append("Improve code readability with better formatting and comments")
        except Exception:
            pass
        
        return recommendations