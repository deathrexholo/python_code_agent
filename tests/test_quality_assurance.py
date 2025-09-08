"""
Comprehensive tests for the quality assurance and metrics system.

This module tests all components of the quality assurance system including:
- Quality analyzer
- Metrics collector
- Coverage analyzer
- Maintainability scorer
- Standards validator
"""

import unittest
from unittest.mock import Mock, patch
import ast

from python_code_agent.quality.quality_analyzer import QualityAnalyzer, QualityReport
from python_code_agent.quality.metrics_collector import MetricsCollector
from python_code_agent.quality.coverage_analyzer import CoverageAnalyzer
from python_code_agent.quality.maintainability_scorer import MaintainabilityScorer
from python_code_agent.quality.standards_validator import StandardsValidator, StandardsViolation
from python_code_agent.models import CodingStandards


class TestQualityAnalyzer(unittest.TestCase):
    """Test cases for the QualityAnalyzer class."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.quality_analyzer = QualityAnalyzer()
        
        # Sample code for testing
        self.sample_code = '''
def calculate_sum(a, b):
    """Calculate the sum of two numbers."""
    if not isinstance(a, (int, float)) or not isinstance(b, (int, float)):
        raise ValueError("Arguments must be numbers")
    return a + b

class Calculator:
    """A simple calculator class."""
    
    def __init__(self):
        self.history = []
    
    def add(self, a, b):
        """Add two numbers."""
        result = calculate_sum(a, b)
        self.history.append(f"{a} + {b} = {result}")
        return result
    
    def get_history(self):
        """Get calculation history."""
        return self.history.copy()
'''
        
        self.sample_test_code = '''
import unittest
from calculator import Calculator, calculate_sum

class TestCalculator(unittest.TestCase):
    
    def setUp(self):
        self.calc = Calculator()
    
    def test_calculate_sum(self):
        self.assertEqual(calculate_sum(2, 3), 5)
        self.assertEqual(calculate_sum(-1, 1), 0)
    
    def test_calculate_sum_invalid_input(self):
        with self.assertRaises(ValueError):
            calculate_sum("a", 2)
    
    def test_calculator_add(self):
        result = self.calc.add(5, 3)
        self.assertEqual(result, 8)
        self.assertIn("5 + 3 = 8", self.calc.get_history())
    
    def test_get_history(self):
        self.calc.add(1, 2)
        self.calc.add(3, 4)
        history = self.calc.get_history()
        self.assertEqual(len(history), 2)

if __name__ == "__main__":
    unittest.main()
'''
    
    def test_analyze_code_quality_success(self):
        """Test successful comprehensive quality analysis."""
        report = self.quality_analyzer.analyze_code_quality(self.sample_code, self.sample_test_code)
        
        # Verify report structure
        self.assertIsInstance(report, QualityReport)
        self.assertIsInstance(report.overall_score, float)
        self.assertGreaterEqual(report.overall_score, 0)
        self.assertLessEqual(report.overall_score, 100)
        
        # Verify report components
        self.assertIn("metrics", report.to_dict())
        self.assertIn("coverage_report", report.to_dict())
        self.assertIn("maintainability_score", report.to_dict())
        self.assertIn("standards_compliance", report.to_dict())
        self.assertIn("recommendations", report.to_dict())
        self.assertIn("issues", report.to_dict())
    
    def test_analyze_code_quality_without_tests(self):
        """Test quality analysis without test code."""
        report = self.quality_analyzer.analyze_code_quality(self.sample_code)
        
        self.assertIsInstance(report, QualityReport)
        self.assertGreaterEqual(report.overall_score, 0)
        self.assertLessEqual(report.overall_score, 100)
        
        # Coverage report should be empty but present
        self.assertEqual(report.coverage_report, {})
    
    def test_analyze_code_quality_invalid_syntax(self):
        """Test quality analysis with invalid syntax."""
        invalid_code = "def invalid_function(\n    pass"
        
        report = self.quality_analyzer.analyze_code_quality(invalid_code)
        
        # Should return a report with error information
        self.assertIsInstance(report, QualityReport)
        self.assertEqual(report.overall_score, 0.0)
        self.assertTrue(len(report.issues) > 0)
        self.assertEqual(report.issues[0]["type"], "analysis_error")
    
    def test_analyze_metrics_only(self):
        """Test metrics-only analysis."""
        metrics = self.quality_analyzer.analyze_metrics_only(self.sample_code)
        
        self.assertIsInstance(metrics, dict)
        self.assertIn("lines_of_code", metrics)
        self.assertIn("cyclomatic_complexity", metrics)
        self.assertIn("structure_metrics", metrics)
    
    def test_analyze_coverage_only(self):
        """Test coverage-only analysis."""
        coverage = self.quality_analyzer.analyze_coverage_only(self.sample_code, self.sample_test_code)
        
        self.assertIsInstance(coverage, dict)
        self.assertIn("overall_coverage", coverage)
        self.assertIn("line_coverage", coverage)
        self.assertIn("function_coverage", coverage)
    
    def test_validate_standards_only(self):
        """Test standards validation only."""
        compliance = self.quality_analyzer.validate_standards_only(self.sample_code)
        
        self.assertIsInstance(compliance, dict)
        self.assertIn("compliance_score", compliance)
        self.assertIn("violations", compliance)


class TestMetricsCollector(unittest.TestCase):
    """Test cases for the MetricsCollector class."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.metrics_collector = MetricsCollector()
        
        self.sample_code = '''
def simple_function():
    """A simple function."""
    return "Hello, World!"

class SimpleClass:
    """A simple class."""
    
    def __init__(self, value):
        self.value = value
    
    def get_value(self):
        return self.value

# This is a comment
x = 42
'''
    
    def test_collect_metrics_success(self):
        """Test successful metrics collection."""
        metrics = self.metrics_collector.collect_metrics(self.sample_code)
        
        # Verify all metric categories are present
        expected_categories = [
            "lines_of_code", "cyclomatic_complexity", "halstead_metrics",
            "structure_metrics", "import_metrics", "documentation_metrics",
            "naming_metrics", "duplication_metrics"
        ]
        
        for category in expected_categories:
            self.assertIn(category, metrics)
    
    def test_lines_of_code_metrics(self):
        """Test lines of code metrics calculation."""
        metrics = self.metrics_collector.collect_metrics(self.sample_code)
        loc_metrics = metrics["lines_of_code"]
        
        self.assertIn("total", loc_metrics)
        self.assertIn("code", loc_metrics)
        self.assertIn("blank", loc_metrics)
        self.assertIn("comments", loc_metrics)
        self.assertIn("docstrings", loc_metrics)
        
        # Verify reasonable values
        self.assertGreater(loc_metrics["total"], 0)
        self.assertGreaterEqual(loc_metrics["code"], 0)
        self.assertGreaterEqual(loc_metrics["comments"], 0)
    
    def test_complexity_metrics(self):
        """Test cyclomatic complexity metrics."""
        complex_code = '''
def complex_function(x, y, z):
    if x > 0:
        if y > 0:
            for i in range(z):
                if i % 2 == 0:
                    try:
                        result = x / i
                    except ZeroDivisionError:
                        result = 0
                else:
                    result = x * i
        else:
            result = x - y
    else:
        result = 0
    return result
'''
        
        metrics = self.metrics_collector.collect_metrics(complex_code)
        complexity_metrics = metrics["cyclomatic_complexity"]
        
        self.assertIn("average", complexity_metrics)
        self.assertIn("maximum", complexity_metrics)
        self.assertIn("functions", complexity_metrics)
        
        # Complex function should have higher complexity
        self.assertGreater(complexity_metrics["maximum"], 1)
    
    def test_structure_metrics(self):
        """Test code structure metrics."""
        metrics = self.metrics_collector.collect_metrics(self.sample_code)
        structure_metrics = metrics["structure_metrics"]
        
        self.assertIn("functions", structure_metrics)
        self.assertIn("classes", structure_metrics)
        self.assertIn("methods", structure_metrics)
        
        # Should detect the function and class in sample code
        self.assertGreaterEqual(structure_metrics["functions"], 1)
        self.assertGreaterEqual(structure_metrics["classes"], 1)
    
    def test_naming_metrics(self):
        """Test naming convention metrics."""
        good_naming_code = '''
def calculate_total():
    pass

class UserAccount:
    pass

MAX_RETRIES = 3
'''
        
        metrics = self.metrics_collector.collect_metrics(good_naming_code)
        naming_metrics = metrics["naming_metrics"]
        
        self.assertIn("function_naming_compliance", naming_metrics)
        self.assertIn("class_naming_compliance", naming_metrics)
        self.assertIn("overall_naming_compliance", naming_metrics)
        
        # Good naming should have high compliance
        self.assertGreater(naming_metrics["overall_naming_compliance"], 0.5)
    
    def test_collect_metrics_syntax_error(self):
        """Test metrics collection with syntax error."""
        invalid_code = "def invalid_function(\n    pass"
        
        metrics = self.metrics_collector.collect_metrics(invalid_code)
        
        self.assertIn("error", metrics)
        self.assertIn("Syntax error", metrics["error"])


class TestCoverageAnalyzer(unittest.TestCase):
    """Test cases for the CoverageAnalyzer class."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.coverage_analyzer = CoverageAnalyzer()
        
        self.source_code = '''
def add(a, b):
    """Add two numbers."""
    return a + b

def subtract(a, b):
    """Subtract two numbers."""
    return a - b

def divide(a, b):
    """Divide two numbers."""
    if b == 0:
        raise ValueError("Cannot divide by zero")
    return a / b
'''
        
        self.test_code = '''
import unittest

class TestMath(unittest.TestCase):
    
    def test_add(self):
        self.assertEqual(add(2, 3), 5)
        self.assertEqual(add(-1, 1), 0)
    
    def test_subtract(self):
        self.assertEqual(subtract(5, 3), 2)
    
    def test_divide_valid(self):
        self.assertEqual(divide(6, 2), 3)
    
    def test_divide_by_zero(self):
        with self.assertRaises(ValueError):
            divide(5, 0)
'''
    
    def test_analyze_coverage_success(self):
        """Test successful coverage analysis."""
        coverage_report = self.coverage_analyzer.analyze_coverage(self.source_code, self.test_code)
        
        # Verify report structure
        self.assertIn("overall_coverage", coverage_report)
        self.assertIn("line_coverage", coverage_report)
        self.assertIn("function_coverage", coverage_report)
        self.assertIn("branch_coverage", coverage_report)
        self.assertIn("test_quality", coverage_report)
        
        # Verify coverage values are reasonable
        self.assertGreaterEqual(coverage_report["overall_coverage"], 0)
        self.assertLessEqual(coverage_report["overall_coverage"], 100)
    
    def test_function_coverage_calculation(self):
        """Test function coverage calculation."""
        coverage_report = self.coverage_analyzer.analyze_coverage(self.source_code, self.test_code)
        function_coverage = coverage_report["function_coverage"]
        
        self.assertIn("percentage", function_coverage)
        self.assertIn("covered_functions", function_coverage)
        self.assertIn("total_functions", function_coverage)
        self.assertIn("uncovered_functions", function_coverage)
        
        # Should detect functions in source code
        self.assertGreater(function_coverage["total_functions"], 0)
    
    def test_test_quality_assessment(self):
        """Test test quality assessment."""
        coverage_report = self.coverage_analyzer.analyze_coverage(self.source_code, self.test_code)
        test_quality = coverage_report["test_quality"]
        
        self.assertIn("score", test_quality)
        self.assertIn("assertions_per_test", test_quality)
        self.assertIn("total_tests", test_quality)
        
        # Should detect test functions
        self.assertGreater(test_quality["total_tests"], 0)
    
    def test_coverage_gaps_identification(self):
        """Test coverage gaps identification."""
        coverage_report = self.coverage_analyzer.analyze_coverage(self.source_code, self.test_code)
        
        self.assertIn("coverage_gaps", coverage_report)
        self.assertIn("recommendations", coverage_report)
        
        # Should provide recommendations
        self.assertIsInstance(coverage_report["recommendations"], list)
    
    def test_analyze_coverage_no_tests(self):
        """Test coverage analysis with no test code."""
        coverage_report = self.coverage_analyzer.analyze_coverage(self.source_code, "")
        
        # Should still return a valid report
        self.assertIn("overall_coverage", coverage_report)
        self.assertEqual(coverage_report["overall_coverage"], 0.0)


class TestMaintainabilityScorer(unittest.TestCase):
    """Test cases for the MaintainabilityScorer class."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.maintainability_scorer = MaintainabilityScorer()
        
        self.good_code = '''
"""A well-structured module."""

def calculate_area(length, width):
    """Calculate the area of a rectangle."""
    if length <= 0 or width <= 0:
        raise ValueError("Length and width must be positive")
    return length * width

class Rectangle:
    """A rectangle class."""
    
    def __init__(self, length, width):
        """Initialize rectangle with length and width."""
        self.length = length
        self.width = width
    
    def area(self):
        """Calculate the area."""
        return calculate_area(self.length, self.width)
'''
        
        self.poor_code = '''
def f(x,y,z,a,b,c,d,e,f,g):
    if x>0:
        if y>0:
            if z>0:
                if a>0:
                    if b>0:
                        if c>0:
                            if d>0:
                                if e>0:
                                    if f>0:
                                        return g
    return 0

class c:
    def m(self):
        pass
'''
    
    def test_calculate_score_good_code(self):
        """Test maintainability score for good code."""
        score = self.maintainability_scorer.calculate_score(self.good_code)
        
        self.assertIsInstance(score, float)
        self.assertGreaterEqual(score, 0)
        self.assertLessEqual(score, 100)
        
        # Good code should have a decent score
        self.assertGreater(score, 50)
    
    def test_calculate_score_poor_code(self):
        """Test maintainability score for poor code."""
        score = self.maintainability_scorer.calculate_score(self.poor_code)
        
        self.assertIsInstance(score, float)
        self.assertGreaterEqual(score, 0)
        self.assertLessEqual(score, 100)
        
        # Poor code should have a lower score than good code
        good_score = self.maintainability_scorer.calculate_score(self.good_code)
        self.assertLess(score, good_score)
    
    def test_get_detailed_analysis(self):
        """Test detailed maintainability analysis."""
        analysis = self.maintainability_scorer.get_detailed_analysis(self.good_code)
        
        # Verify analysis structure
        expected_keys = [
            "overall_score", "complexity_analysis", "readability_analysis",
            "structure_analysis", "documentation_analysis", "naming_analysis",
            "issues", "recommendations"
        ]
        
        for key in expected_keys:
            self.assertIn(key, analysis)
    
    def test_calculate_score_empty_code(self):
        """Test maintainability score for empty code."""
        score = self.maintainability_scorer.calculate_score("")
        
        # Empty code should return a default score
        self.assertIsInstance(score, float)
        self.assertGreaterEqual(score, 0)
    
    def test_calculate_score_syntax_error(self):
        """Test maintainability score with syntax error."""
        invalid_code = "def invalid_function(\n    pass"
        
        score = self.maintainability_scorer.calculate_score(invalid_code)
        
        # Should return 0 for invalid code
        self.assertEqual(score, 0.0)


class TestStandardsValidator(unittest.TestCase):
    """Test cases for the StandardsValidator class."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.standards = CodingStandards()
        self.validator = StandardsValidator(self.standards)
        
        self.compliant_code = '''
"""A module that follows coding standards."""

import os
import sys

MAX_RETRIES = 3


def calculate_sum(first_number, second_number):
    """Calculate the sum of two numbers."""
    if not isinstance(first_number, (int, float)):
        raise ValueError("First number must be numeric")
    
    if not isinstance(second_number, (int, float)):
        raise ValueError("Second number must be numeric")
    
    return first_number + second_number


class NumberCalculator:
    """A calculator for number operations."""
    
    def __init__(self):
        """Initialize the calculator."""
        self.history = []
    
    def add_numbers(self, first, second):
        """Add two numbers and store in history."""
        result = calculate_sum(first, second)
        self.history.append(f"{first} + {second} = {result}")
        return result
'''
        
        self.non_compliant_code = '''
import os,sys
def badFunction(x,y):
    if x>0:
        return x+y
    else:return 0
class badClass:
    def badMethod(self):
        pass
'''
    
    def test_validate_compliance_success(self):
        """Test successful standards validation."""
        compliance_report = self.validator.validate_compliance(self.compliant_code)
        
        # Verify report structure
        self.assertIn("compliance_score", compliance_report)
        self.assertIn("total_violations", compliance_report)
        self.assertIn("violations", compliance_report)
        self.assertIn("violations_by_severity", compliance_report)
        
        # Compliant code should have high compliance score
        self.assertGreater(compliance_report["compliance_score"], 80)
    
    def test_validate_compliance_violations(self):
        """Test standards validation with violations."""
        compliance_report = self.validator.validate_compliance(self.non_compliant_code)
        
        # Should detect violations
        self.assertGreater(compliance_report["total_violations"], 0)
        self.assertLess(compliance_report["compliance_score"], 100)
        
        # Should have violation details
        violations = compliance_report["violations"]
        self.assertGreater(len(violations), 0)
        
        # Each violation should have required fields
        for violation in violations:
            self.assertIn("rule", violation)
            self.assertIn("message", violation)
            self.assertIn("severity", violation)
    
    def test_line_length_validation(self):
        """Test line length validation."""
        long_line_code = 'x = "This is a very long line that exceeds the maximum line length limit and should trigger a violation"'
        
        compliance_report = self.validator.validate_compliance(long_line_code)
        
        # Should detect line length violation
        violations = compliance_report["violations"]
        line_length_violations = [v for v in violations if v["rule"] == "E501"]
        self.assertGreater(len(line_length_violations), 0)
    
    def test_naming_convention_validation(self):
        """Test naming convention validation."""
        bad_naming_code = '''
def BadFunctionName():
    pass

class bad_class_name:
    pass

VARIABLE_name = 42
'''
        
        compliance_report = self.validator.validate_compliance(bad_naming_code)
        
        # Should detect naming violations
        violations = compliance_report["violations"]
        naming_violations = [v for v in violations if v["rule"].startswith("N")]
        self.assertGreater(len(naming_violations), 0)
    
    def test_import_validation(self):
        """Test import statement validation."""
        bad_import_code = '''
import os, sys
def some_function():
    pass
import json  # Import after code
'''
        
        compliance_report = self.validator.validate_compliance(bad_import_code)
        
        # Should detect import violations
        violations = compliance_report["violations"]
        import_violations = [v for v in violations if v["rule"] in ["E401", "E402"]]
        self.assertGreater(len(import_violations), 0)
    
    def test_validate_compliance_syntax_error(self):
        """Test standards validation with syntax error."""
        invalid_code = "def invalid_function(\n    pass"
        
        compliance_report = self.validator.validate_compliance(invalid_code)
        
        # Should return error information
        self.assertIn("error", compliance_report)
        self.assertEqual(compliance_report["compliance_score"], 0.0)


class TestStandardsViolation(unittest.TestCase):
    """Test cases for the StandardsViolation dataclass."""
    
    def test_standards_violation_creation(self):
        """Test creating a standards violation."""
        violation = StandardsViolation(
            rule="E501",
            message="Line too long",
            line=10,
            severity="medium",
            suggestion="Break the line"
        )
        
        self.assertEqual(violation.rule, "E501")
        self.assertEqual(violation.message, "Line too long")
        self.assertEqual(violation.line, 10)
        self.assertEqual(violation.severity, "medium")
        self.assertEqual(violation.suggestion, "Break the line")
    
    def test_standards_violation_defaults(self):
        """Test standards violation with default values."""
        violation = StandardsViolation(
            rule="W291",
            message="Trailing whitespace"
        )
        
        self.assertEqual(violation.rule, "W291")
        self.assertEqual(violation.message, "Trailing whitespace")
        self.assertIsNone(violation.line)
        self.assertEqual(violation.severity, "medium")
        self.assertIsNone(violation.suggestion)


class TestQualityIntegration(unittest.TestCase):
    """Integration tests for the complete quality system."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.quality_analyzer = QualityAnalyzer()
        
        # Real-world example code
        self.example_code = '''
"""
A simple task management system.
"""

import json
from datetime import datetime
from typing import List, Dict, Optional


class Task:
    """Represents a single task."""
    
    def __init__(self, title: str, description: str = ""):
        """Initialize a new task."""
        self.title = title
        self.description = description
        self.created_at = datetime.now()
        self.completed = False
        self.completed_at: Optional[datetime] = None
    
    def mark_completed(self) -> None:
        """Mark the task as completed."""
        if not self.completed:
            self.completed = True
            self.completed_at = datetime.now()
    
    def to_dict(self) -> Dict:
        """Convert task to dictionary."""
        return {
            "title": self.title,
            "description": self.description,
            "created_at": self.created_at.isoformat(),
            "completed": self.completed,
            "completed_at": self.completed_at.isoformat() if self.completed_at else None
        }


class TaskManager:
    """Manages a collection of tasks."""
    
    def __init__(self):
        """Initialize the task manager."""
        self.tasks: List[Task] = []
    
    def add_task(self, title: str, description: str = "") -> Task:
        """Add a new task."""
        if not title.strip():
            raise ValueError("Task title cannot be empty")
        
        task = Task(title, description)
        self.tasks.append(task)
        return task
    
    def complete_task(self, task_index: int) -> None:
        """Complete a task by index."""
        if 0 <= task_index < len(self.tasks):
            self.tasks[task_index].mark_completed()
        else:
            raise IndexError("Task index out of range")
    
    def get_pending_tasks(self) -> List[Task]:
        """Get all pending tasks."""
        return [task for task in self.tasks if not task.completed]
    
    def get_completed_tasks(self) -> List[Task]:
        """Get all completed tasks."""
        return [task for task in self.tasks if task.completed]
    
    def save_to_file(self, filename: str) -> None:
        """Save tasks to a JSON file."""
        try:
            with open(filename, 'w') as f:
                tasks_data = [task.to_dict() for task in self.tasks]
                json.dump(tasks_data, f, indent=2)
        except IOError as e:
            raise IOError(f"Failed to save tasks: {e}")
'''
        
        self.example_test_code = '''
import unittest
from datetime import datetime
from task_manager import Task, TaskManager


class TestTask(unittest.TestCase):
    """Test cases for the Task class."""
    
    def test_task_creation(self):
        """Test creating a new task."""
        task = Task("Test task", "Test description")
        
        self.assertEqual(task.title, "Test task")
        self.assertEqual(task.description, "Test description")
        self.assertFalse(task.completed)
        self.assertIsNone(task.completed_at)
        self.assertIsInstance(task.created_at, datetime)
    
    def test_mark_completed(self):
        """Test marking a task as completed."""
        task = Task("Test task")
        task.mark_completed()
        
        self.assertTrue(task.completed)
        self.assertIsInstance(task.completed_at, datetime)
    
    def test_to_dict(self):
        """Test converting task to dictionary."""
        task = Task("Test task", "Test description")
        task_dict = task.to_dict()
        
        self.assertEqual(task_dict["title"], "Test task")
        self.assertEqual(task_dict["description"], "Test description")
        self.assertFalse(task_dict["completed"])


class TestTaskManager(unittest.TestCase):
    """Test cases for the TaskManager class."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.manager = TaskManager()
    
    def test_add_task(self):
        """Test adding a new task."""
        task = self.manager.add_task("New task", "Description")
        
        self.assertEqual(len(self.manager.tasks), 1)
        self.assertEqual(task.title, "New task")
    
    def test_add_empty_task(self):
        """Test adding a task with empty title."""
        with self.assertRaises(ValueError):
            self.manager.add_task("")
    
    def test_complete_task(self):
        """Test completing a task."""
        self.manager.add_task("Task 1")
        self.manager.complete_task(0)
        
        self.assertTrue(self.manager.tasks[0].completed)
    
    def test_complete_invalid_task(self):
        """Test completing a task with invalid index."""
        with self.assertRaises(IndexError):
            self.manager.complete_task(0)
    
    def test_get_pending_tasks(self):
        """Test getting pending tasks."""
        self.manager.add_task("Task 1")
        self.manager.add_task("Task 2")
        self.manager.complete_task(0)
        
        pending = self.manager.get_pending_tasks()
        self.assertEqual(len(pending), 1)
        self.assertEqual(pending[0].title, "Task 2")
    
    def test_get_completed_tasks(self):
        """Test getting completed tasks."""
        self.manager.add_task("Task 1")
        self.manager.add_task("Task 2")
        self.manager.complete_task(0)
        
        completed = self.manager.get_completed_tasks()
        self.assertEqual(len(completed), 1)
        self.assertEqual(completed[0].title, "Task 1")


if __name__ == "__main__":
    unittest.main()
'''
    
    def test_comprehensive_quality_analysis(self):
        """Test comprehensive quality analysis on real-world code."""
        report = self.quality_analyzer.analyze_code_quality(self.example_code, self.example_test_code)
        
        # Verify comprehensive analysis
        self.assertIsInstance(report, QualityReport)
        self.assertGreater(report.overall_score, 0)
        
        # Verify all components analyzed
        report_dict = report.to_dict()
        self.assertIn("metrics", report_dict)
        self.assertIn("coverage_report", report_dict)
        self.assertIn("maintainability_score", report_dict)
        self.assertIn("standards_compliance", report_dict)
        
        # Good code should have reasonable scores
        self.assertGreater(report.overall_score, 60)
        self.assertGreater(report.maintainability_score, 60)
    
    def test_quality_recommendations(self):
        """Test quality improvement recommendations."""
        report = self.quality_analyzer.analyze_code_quality(self.example_code, self.example_test_code)
        
        # Should provide recommendations
        self.assertIsInstance(report.recommendations, list)
        
        # Recommendations should be actionable strings
        for recommendation in report.recommendations:
            self.assertIsInstance(recommendation, str)
            self.assertGreater(len(recommendation), 10)
    
    def test_quality_issues_identification(self):
        """Test quality issues identification."""
        poor_code = '''
def f(x):
    if x>0:
        if x>10:
            if x>100:
                return x*2
    return 0
'''
        
        report = self.quality_analyzer.analyze_code_quality(poor_code)
        
        # Should identify issues in poor code
        self.assertGreater(len(report.issues), 0)
        
        # Issues should have proper structure
        for issue in report.issues:
            self.assertIn("type", issue)
            self.assertIn("severity", issue)
            self.assertIn("message", issue)


if __name__ == "__main__":
    unittest.main()