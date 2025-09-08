"""
Code coverage analysis module.

This module provides test coverage analysis capabilities for generated code,
including line coverage, branch coverage, and function coverage analysis.
"""

import ast
import re
import logging
from typing import Dict, Any, List, Set, Tuple
from collections import defaultdict


class CoverageAnalyzer:
    """
    Analyzes test coverage for generated code.
    
    This class provides comprehensive coverage analysis including:
    - Line coverage analysis
    - Function coverage analysis
    - Branch coverage estimation
    - Test quality assessment
    """
    
    def __init__(self):
        """Initialize the coverage analyzer."""
        self.logger = logging.getLogger(__name__)
    
    def analyze_coverage(self, source_code: str, test_code: str) -> Dict[str, Any]:
        """
        Analyze test coverage for the given source and test code.
        
        Args:
            source_code: The source code to analyze coverage for
            test_code: The test code that provides coverage
            
        Returns:
            Dict[str, Any]: Comprehensive coverage analysis results
        """
        try:
            self.logger.info("Analyzing test coverage")
            
            # Parse both source and test code
            source_tree = ast.parse(source_code)
            test_tree = ast.parse(test_code)
            
            # Extract coverage information
            source_info = self._extract_source_info(source_tree, source_code)
            test_info = self._extract_test_info(test_tree, test_code)
            
            # Calculate coverage metrics
            line_coverage = self._calculate_line_coverage(source_info, test_info)
            function_coverage = self._calculate_function_coverage(source_info, test_info)
            branch_coverage = self._estimate_branch_coverage(source_info, test_info)
            
            # Calculate overall coverage
            overall_coverage = self._calculate_overall_coverage(
                line_coverage, function_coverage, branch_coverage
            )
            
            # Generate coverage report
            coverage_report = {
                "overall_coverage": overall_coverage,
                "line_coverage": line_coverage,
                "function_coverage": function_coverage,
                "branch_coverage": branch_coverage,
                "test_quality": self._assess_test_quality(test_info),
                "uncovered_lines": self._find_uncovered_lines(source_info, test_info),
                "coverage_gaps": self._identify_coverage_gaps(source_info, test_info),
                "recommendations": self._generate_coverage_recommendations(
                    source_info, test_info, overall_coverage
                )
            }
            
            self.logger.debug(f"Coverage analysis completed. Overall coverage: {overall_coverage:.1f}%")
            return coverage_report
            
        except Exception as e:
            self.logger.error(f"Coverage analysis failed: {str(e)}")
            return {
                "error": f"Coverage analysis failed: {str(e)}",
                "overall_coverage": 0.0
            }
    
    def _extract_source_info(self, tree: ast.AST, source_code: str) -> Dict[str, Any]:
        """
        Extract information about the source code for coverage analysis.
        
        Args:
            tree: AST of the source code
            source_code: Original source code
            
        Returns:
            Dict[str, Any]: Source code information
        """
        functions = []
        classes = []
        executable_lines = set()
        branch_points = []
        
        lines = source_code.split('\n')
        
        class SourceVisitor(ast.NodeVisitor):
            def visit_FunctionDef(self, node):
                functions.append({
                    "name": node.name,
                    "line_start": node.lineno,
                    "line_end": self._get_node_end_line(node),
                    "args": [arg.arg for arg in node.args.args],
                    "is_method": False  # Will be updated if inside class
                })
                
                # Mark executable lines in function
                for line_num in range(node.lineno, self._get_node_end_line(node) + 1):
                    if line_num <= len(lines) and lines[line_num - 1].strip():
                        executable_lines.add(line_num)
                
                self.generic_visit(node)
            
            def visit_AsyncFunctionDef(self, node):
                self.visit_FunctionDef(node)
            
            def visit_ClassDef(self, node):
                classes.append({
                    "name": node.name,
                    "line_start": node.lineno,
                    "line_end": self._get_node_end_line(node),
                    "methods": []
                })
                
                # Mark methods in this class
                for child in ast.walk(node):
                    if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef)):
                        for func in functions:
                            if func["name"] == child.name:
                                func["is_method"] = True
                                classes[-1]["methods"].append(func["name"])
                
                self.generic_visit(node)
            
            def visit_If(self, node):
                branch_points.append({
                    "type": "if",
                    "line": node.lineno,
                    "branches": 2  # if and else
                })
                self.generic_visit(node)
            
            def visit_For(self, node):
                branch_points.append({
                    "type": "for",
                    "line": node.lineno,
                    "branches": 2  # loop and no-loop
                })
                self.generic_visit(node)
            
            def visit_While(self, node):
                branch_points.append({
                    "type": "while",
                    "line": node.lineno,
                    "branches": 2  # loop and no-loop
                })
                self.generic_visit(node)
            
            def visit_Try(self, node):
                branches = 1 + len(node.handlers)  # try + except handlers
                if node.orelse:
                    branches += 1  # else clause
                if node.finalbody:
                    branches += 1  # finally clause
                
                branch_points.append({
                    "type": "try",
                    "line": node.lineno,
                    "branches": branches
                })
                self.generic_visit(node)
            
            def _get_node_end_line(self, node):
                """Get the end line number of a node."""
                if hasattr(node, 'end_lineno') and node.end_lineno:
                    return node.end_lineno
                
                # Fallback: find the maximum line number in the node
                max_line = node.lineno
                for child in ast.walk(node):
                    if hasattr(child, 'lineno') and child.lineno:
                        max_line = max(max_line, child.lineno)
                return max_line
        
        visitor = SourceVisitor()
        visitor.visit(tree)
        
        # Add remaining executable lines (not in functions/classes)
        for i, line in enumerate(lines, 1):
            stripped = line.strip()
            if (stripped and 
                not stripped.startswith('#') and 
                not stripped.startswith('"""') and
                not stripped.startswith("'''")):
                executable_lines.add(i)
        
        return {
            "functions": functions,
            "classes": classes,
            "executable_lines": executable_lines,
            "branch_points": branch_points,
            "total_lines": len(lines),
            "total_executable_lines": len(executable_lines)
        }
    
    def _extract_test_info(self, tree: ast.AST, test_code: str) -> Dict[str, Any]:
        """
        Extract information about the test code.
        
        Args:
            tree: AST of the test code
            test_code: Original test code
            
        Returns:
            Dict[str, Any]: Test code information
        """
        test_functions = []
        tested_functions = set()
        test_assertions = []
        mock_usage = []
        
        class TestVisitor(ast.NodeVisitor):
            def visit_FunctionDef(self, node):
                if node.name.startswith('test_'):
                    test_functions.append({
                        "name": node.name,
                        "line_start": node.lineno,
                        "tested_function": self._extract_tested_function(node.name),
                        "assertions": self._count_assertions(node),
                        "mocks": self._find_mocks(node)
                    })
                    
                    # Try to identify what function this test is testing
                    tested_func = self._extract_tested_function(node.name)
                    if tested_func:
                        tested_functions.add(tested_func)
                
                self.generic_visit(node)
            
            def visit_Call(self, node):
                # Look for assertion calls
                if isinstance(node.func, ast.Attribute):
                    if node.func.attr.startswith('assert'):
                        test_assertions.append({
                            "type": node.func.attr,
                            "line": node.lineno
                        })
                elif isinstance(node.func, ast.Name):
                    if node.func.id.startswith('assert'):
                        test_assertions.append({
                            "type": node.func.id,
                            "line": node.lineno
                        })
                    elif 'mock' in node.func.id.lower():
                        mock_usage.append({
                            "type": node.func.id,
                            "line": node.lineno
                        })
                
                self.generic_visit(node)
            
            def _extract_tested_function(self, test_name):
                """Extract the function name being tested from test name."""
                if test_name.startswith('test_'):
                    return test_name[5:]  # Remove 'test_' prefix
                return None
            
            def _count_assertions(self, node):
                """Count assertions in a test function."""
                count = 0
                for child in ast.walk(node):
                    if isinstance(child, ast.Call):
                        if isinstance(child.func, ast.Attribute):
                            if child.func.attr.startswith('assert'):
                                count += 1
                        elif isinstance(child.func, ast.Name):
                            if child.func.id.startswith('assert'):
                                count += 1
                return count
            
            def _find_mocks(self, node):
                """Find mock usage in a test function."""
                mocks = []
                for child in ast.walk(node):
                    if isinstance(child, ast.Call) and isinstance(child.func, ast.Name):
                        if 'mock' in child.func.id.lower():
                            mocks.append(child.func.id)
                return mocks
        
        visitor = TestVisitor()
        visitor.visit(tree)
        
        return {
            "test_functions": test_functions,
            "tested_functions": tested_functions,
            "test_assertions": test_assertions,
            "mock_usage": mock_usage,
            "total_tests": len(test_functions),
            "total_assertions": len(test_assertions)
        }
    
    def _calculate_line_coverage(self, source_info: Dict[str, Any], 
                               test_info: Dict[str, Any]) -> Dict[str, Any]:
        """
        Calculate line coverage metrics.
        
        Args:
            source_info: Source code information
            test_info: Test code information
            
        Returns:
            Dict[str, Any]: Line coverage metrics
        """
        executable_lines = source_info["executable_lines"]
        total_executable = len(executable_lines)
        
        if total_executable == 0:
            return {
                "percentage": 100.0,
                "covered_lines": 0,
                "total_lines": 0,
                "uncovered_lines": []
            }
        
        # Estimate covered lines based on tested functions
        covered_lines = set()
        
        for test_func in test_info["test_functions"]:
            tested_func_name = test_func["tested_function"]
            if tested_func_name:
                # Find the corresponding source function
                for source_func in source_info["functions"]:
                    if source_func["name"] == tested_func_name:
                        # Add lines from this function as covered
                        for line in range(source_func["line_start"], source_func["line_end"] + 1):
                            if line in executable_lines:
                                covered_lines.add(line)
        
        # If we have test functions but no clear mapping, assume some coverage
        if test_info["total_tests"] > 0 and len(covered_lines) == 0:
            # Estimate coverage based on number of tests vs functions
            coverage_ratio = min(1.0, test_info["total_tests"] / max(1, len(source_info["functions"])))
            estimated_covered = int(total_executable * coverage_ratio * 0.7)  # Conservative estimate
            covered_lines = set(list(executable_lines)[:estimated_covered])
        
        coverage_percentage = (len(covered_lines) / total_executable) * 100
        uncovered_lines = list(executable_lines - covered_lines)
        
        return {
            "percentage": coverage_percentage,
            "covered_lines": len(covered_lines),
            "total_lines": total_executable,
            "uncovered_lines": sorted(uncovered_lines)
        }
    
    def _calculate_function_coverage(self, source_info: Dict[str, Any], 
                                   test_info: Dict[str, Any]) -> Dict[str, Any]:
        """
        Calculate function coverage metrics.
        
        Args:
            source_info: Source code information
            test_info: Test code information
            
        Returns:
            Dict[str, Any]: Function coverage metrics
        """
        total_functions = len(source_info["functions"])
        tested_functions = test_info["tested_functions"]
        
        if total_functions == 0:
            return {
                "percentage": 100.0,
                "covered_functions": 0,
                "total_functions": 0,
                "uncovered_functions": []
            }
        
        # Find which functions are actually covered
        covered_functions = []
        uncovered_functions = []
        
        for func in source_info["functions"]:
            if func["name"] in tested_functions:
                covered_functions.append(func["name"])
            else:
                uncovered_functions.append(func["name"])
        
        coverage_percentage = (len(covered_functions) / total_functions) * 100
        
        return {
            "percentage": coverage_percentage,
            "covered_functions": len(covered_functions),
            "total_functions": total_functions,
            "uncovered_functions": uncovered_functions,
            "covered_function_names": covered_functions
        }
    
    def _estimate_branch_coverage(self, source_info: Dict[str, Any], 
                                test_info: Dict[str, Any]) -> Dict[str, Any]:
        """
        Estimate branch coverage based on test complexity.
        
        Args:
            source_info: Source code information
            test_info: Test code information
            
        Returns:
            Dict[str, Any]: Branch coverage estimates
        """
        total_branches = sum(bp["branches"] for bp in source_info["branch_points"])
        
        if total_branches == 0:
            return {
                "percentage": 100.0,
                "covered_branches": 0,
                "total_branches": 0,
                "branch_points": []
            }
        
        # Estimate branch coverage based on test quality
        test_quality_factor = min(1.0, test_info["total_assertions"] / max(1, total_branches))
        estimated_covered_branches = int(total_branches * test_quality_factor * 0.6)  # Conservative
        
        coverage_percentage = (estimated_covered_branches / total_branches) * 100
        
        return {
            "percentage": coverage_percentage,
            "covered_branches": estimated_covered_branches,
            "total_branches": total_branches,
            "branch_points": source_info["branch_points"]
        }
    
    def _calculate_overall_coverage(self, line_coverage: Dict[str, Any],
                                  function_coverage: Dict[str, Any],
                                  branch_coverage: Dict[str, Any]) -> float:
        """
        Calculate overall coverage score.
        
        Args:
            line_coverage: Line coverage metrics
            function_coverage: Function coverage metrics
            branch_coverage: Branch coverage metrics
            
        Returns:
            float: Overall coverage percentage
        """
        # Weighted average of different coverage types
        weights = {
            "line": 0.4,
            "function": 0.4,
            "branch": 0.2
        }
        
        overall = (
            line_coverage["percentage"] * weights["line"] +
            function_coverage["percentage"] * weights["function"] +
            branch_coverage["percentage"] * weights["branch"]
        )
        
        return min(100.0, max(0.0, overall))
    
    def _assess_test_quality(self, test_info: Dict[str, Any]) -> Dict[str, Any]:
        """
        Assess the quality of the test code.
        
        Args:
            test_info: Test code information
            
        Returns:
            Dict[str, Any]: Test quality assessment
        """
        total_tests = test_info["total_tests"]
        total_assertions = test_info["total_assertions"]
        
        if total_tests == 0:
            return {
                "score": 0.0,
                "assertions_per_test": 0.0,
                "has_mocks": False,
                "test_naming_quality": 0.0
            }
        
        assertions_per_test = total_assertions / total_tests
        has_mocks = len(test_info["mock_usage"]) > 0
        
        # Assess test naming quality
        well_named_tests = sum(1 for test in test_info["test_functions"] 
                              if len(test["name"]) > 10 and "_" in test["name"])
        naming_quality = well_named_tests / total_tests
        
        # Calculate overall test quality score
        quality_score = (
            min(100, assertions_per_test * 25) * 0.4 +  # Assertion density
            (100 if has_mocks else 50) * 0.2 +          # Mock usage
            naming_quality * 100 * 0.4                   # Naming quality
        )
        
        return {
            "score": quality_score,
            "assertions_per_test": assertions_per_test,
            "has_mocks": has_mocks,
            "test_naming_quality": naming_quality,
            "total_tests": total_tests,
            "total_assertions": total_assertions
        }
    
    def _find_uncovered_lines(self, source_info: Dict[str, Any], 
                            test_info: Dict[str, Any]) -> List[int]:
        """
        Find specific lines that are not covered by tests.
        
        Args:
            source_info: Source code information
            test_info: Test code information
            
        Returns:
            List[int]: List of uncovered line numbers
        """
        executable_lines = source_info["executable_lines"]
        covered_lines = set()
        
        # Estimate covered lines based on tested functions
        for test_func in test_info["test_functions"]:
            tested_func_name = test_func["tested_function"]
            if tested_func_name:
                for source_func in source_info["functions"]:
                    if source_func["name"] == tested_func_name:
                        for line in range(source_func["line_start"], source_func["line_end"] + 1):
                            if line in executable_lines:
                                covered_lines.add(line)
        
        uncovered = list(executable_lines - covered_lines)
        return sorted(uncovered)
    
    def _identify_coverage_gaps(self, source_info: Dict[str, Any], 
                              test_info: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Identify specific coverage gaps and issues.
        
        Args:
            source_info: Source code information
            test_info: Test code information
            
        Returns:
            List[Dict[str, Any]]: List of coverage gaps
        """
        gaps = []
        
        # Find untested functions
        tested_functions = test_info["tested_functions"]
        for func in source_info["functions"]:
            if func["name"] not in tested_functions:
                gaps.append({
                    "type": "untested_function",
                    "function": func["name"],
                    "line": func["line_start"],
                    "severity": "high" if not func["is_method"] else "medium"
                })
        
        # Find functions with insufficient test coverage
        for test_func in test_info["test_functions"]:
            if test_func["assertions"] < 2:
                gaps.append({
                    "type": "insufficient_assertions",
                    "test_function": test_func["name"],
                    "line": test_func["line_start"],
                    "assertions": test_func["assertions"],
                    "severity": "medium"
                })
        
        # Find complex branch points without adequate testing
        for branch_point in source_info["branch_points"]:
            if branch_point["branches"] > 2:
                gaps.append({
                    "type": "complex_branch_untested",
                    "branch_type": branch_point["type"],
                    "line": branch_point["line"],
                    "branches": branch_point["branches"],
                    "severity": "medium"
                })
        
        return gaps
    
    def _generate_coverage_recommendations(self, source_info: Dict[str, Any],
                                         test_info: Dict[str, Any],
                                         overall_coverage: float) -> List[str]:
        """
        Generate recommendations for improving test coverage.
        
        Args:
            source_info: Source code information
            test_info: Test code information
            overall_coverage: Overall coverage percentage
            
        Returns:
            List[str]: List of recommendations
        """
        recommendations = []
        
        # Overall coverage recommendations
        if overall_coverage < 50:
            recommendations.append("Critical: Test coverage is very low. Add comprehensive tests for all functions.")
        elif overall_coverage < 80:
            recommendations.append("Add more tests to reach the recommended 80% coverage threshold.")
        
        # Function-specific recommendations
        tested_functions = test_info["tested_functions"]
        untested_count = len(source_info["functions"]) - len(tested_functions)
        if untested_count > 0:
            recommendations.append(f"Add tests for {untested_count} untested functions.")
        
        # Test quality recommendations
        if test_info["total_tests"] > 0:
            avg_assertions = test_info["total_assertions"] / test_info["total_tests"]
            if avg_assertions < 2:
                recommendations.append("Increase the number of assertions per test for better validation.")
        
        # Branch coverage recommendations
        if len(source_info["branch_points"]) > 0 and overall_coverage < 70:
            recommendations.append("Add tests to cover different execution paths and edge cases.")
        
        # Mock usage recommendations
        if not test_info["mock_usage"] and len(source_info["functions"]) > 3:
            recommendations.append("Consider using mocks to isolate units under test.")
        
        return recommendations