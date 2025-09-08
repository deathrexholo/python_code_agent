"""
Main quality analyzer that orchestrates all quality assessment components.

This module provides the primary interface for comprehensive code quality analysis,
coordinating metrics collection, coverage analysis, maintainability scoring,
and standards compliance validation.
"""

import ast
import logging
from typing import Dict, Any, List, Optional
from dataclasses import dataclass, field

from ..models import ValidationResult, CodingStandards
from .metrics_collector import MetricsCollector
from .coverage_analyzer import CoverageAnalyzer
from .maintainability_scorer import MaintainabilityScorer
from .standards_validator import StandardsValidator


@dataclass
class QualityReport:
    """Comprehensive quality assessment report."""
    overall_score: float
    metrics: Dict[str, Any] = field(default_factory=dict)
    coverage_report: Dict[str, Any] = field(default_factory=dict)
    maintainability_score: float = 0.0
    standards_compliance: Dict[str, Any] = field(default_factory=dict)
    recommendations: List[str] = field(default_factory=list)
    issues: List[Dict[str, Any]] = field(default_factory=list)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert report to dictionary format."""
        return {
            "overall_score": self.overall_score,
            "metrics": self.metrics,
            "coverage_report": self.coverage_report,
            "maintainability_score": self.maintainability_score,
            "standards_compliance": self.standards_compliance,
            "recommendations": self.recommendations,
            "issues": self.issues
        }


class QualityAnalyzer:
    """
    Main quality analyzer that coordinates all quality assessment components.
    
    This class provides comprehensive code quality analysis by orchestrating:
    - Code metrics collection
    - Test coverage analysis
    - Maintainability scoring
    - Coding standards compliance validation
    """
    
    def __init__(self, coding_standards: Optional[CodingStandards] = None):
        """
        Initialize the quality analyzer.
        
        Args:
            coding_standards: Optional coding standards configuration
        """
        self.logger = logging.getLogger(__name__)
        self.coding_standards = coding_standards or CodingStandards()
        
        # Initialize component analyzers
        self.metrics_collector = MetricsCollector()
        self.coverage_analyzer = CoverageAnalyzer()
        self.maintainability_scorer = MaintainabilityScorer()
        self.standards_validator = StandardsValidator(self.coding_standards)
        
        self.logger.info("Quality analyzer initialized")
    
    def analyze_code_quality(self, source_code: str, test_code: str = "") -> QualityReport:
        """
        Perform comprehensive quality analysis on generated code.
        
        Args:
            source_code: The source code to analyze
            test_code: Optional test code for coverage analysis
            
        Returns:
            QualityReport: Comprehensive quality assessment report
        """
        try:
            self.logger.info("Starting comprehensive code quality analysis")
            
            # Collect code metrics
            self.logger.debug("Collecting code metrics")
            metrics = self.metrics_collector.collect_metrics(source_code)
            
            # Analyze test coverage if test code provided
            coverage_report = {}
            if test_code:
                self.logger.debug("Analyzing test coverage")
                coverage_report = self.coverage_analyzer.analyze_coverage(
                    source_code, test_code
                )
            
            # Calculate maintainability score
            self.logger.debug("Calculating maintainability score")
            maintainability_score = self.maintainability_scorer.calculate_score(source_code)
            
            # Validate coding standards compliance
            self.logger.debug("Validating coding standards compliance")
            standards_compliance = self.standards_validator.validate_compliance(source_code)
            
            # Calculate overall quality score
            overall_score = self._calculate_overall_score(
                metrics, coverage_report, maintainability_score, standards_compliance
            )
            
            # Generate recommendations
            recommendations = self._generate_recommendations(
                metrics, coverage_report, maintainability_score, standards_compliance
            )
            
            # Collect issues
            issues = self._collect_issues(
                metrics, coverage_report, maintainability_score, standards_compliance
            )
            
            # Create quality report
            report = QualityReport(
                overall_score=overall_score,
                metrics=metrics,
                coverage_report=coverage_report,
                maintainability_score=maintainability_score,
                standards_compliance=standards_compliance,
                recommendations=recommendations,
                issues=issues
            )
            
            self.logger.info(f"Quality analysis completed. Overall score: {overall_score:.2f}")
            return report
            
        except Exception as e:
            self.logger.error(f"Quality analysis failed: {str(e)}")
            # Return a basic report with error information
            return QualityReport(
                overall_score=0.0,
                issues=[{
                    "type": "analysis_error",
                    "message": f"Quality analysis failed: {str(e)}",
                    "severity": "high"
                }]
            )
    
    def analyze_metrics_only(self, source_code: str) -> Dict[str, Any]:
        """
        Analyze only code metrics without other quality assessments.
        
        Args:
            source_code: The source code to analyze
            
        Returns:
            Dict[str, Any]: Code metrics
        """
        try:
            self.logger.info("Analyzing code metrics only")
            return self.metrics_collector.collect_metrics(source_code)
        except Exception as e:
            self.logger.error(f"Metrics analysis failed: {str(e)}")
            return {"error": str(e)}
    
    def analyze_coverage_only(self, source_code: str, test_code: str) -> Dict[str, Any]:
        """
        Analyze only test coverage without other quality assessments.
        
        Args:
            source_code: The source code to analyze
            test_code: The test code for coverage analysis
            
        Returns:
            Dict[str, Any]: Coverage analysis results
        """
        try:
            self.logger.info("Analyzing test coverage only")
            return self.coverage_analyzer.analyze_coverage(source_code, test_code)
        except Exception as e:
            self.logger.error(f"Coverage analysis failed: {str(e)}")
            return {"error": str(e)}
    
    def validate_standards_only(self, source_code: str) -> Dict[str, Any]:
        """
        Validate only coding standards compliance without other assessments.
        
        Args:
            source_code: The source code to validate
            
        Returns:
            Dict[str, Any]: Standards compliance results
        """
        try:
            self.logger.info("Validating coding standards only")
            return self.standards_validator.validate_compliance(source_code)
        except Exception as e:
            self.logger.error(f"Standards validation failed: {str(e)}")
            return {"error": str(e)}
    
    def _calculate_overall_score(self, metrics: Dict[str, Any], 
                               coverage_report: Dict[str, Any],
                               maintainability_score: float,
                               standards_compliance: Dict[str, Any]) -> float:
        """
        Calculate overall quality score from component scores.
        
        Args:
            metrics: Code metrics
            coverage_report: Coverage analysis results
            maintainability_score: Maintainability score
            standards_compliance: Standards compliance results
            
        Returns:
            float: Overall quality score (0-100)
        """
        try:
            # Weight factors for different quality aspects
            weights = {
                "complexity": 0.25,
                "coverage": 0.25,
                "maintainability": 0.25,
                "standards": 0.25
            }
            
            # Calculate complexity score (inverse of complexity - lower is better)
            complexity_score = 100.0
            if "cyclomatic_complexity" in metrics:
                # Normalize complexity (1-10 scale, where 1 is best)
                avg_complexity = metrics["cyclomatic_complexity"].get("average", 1)
                complexity_score = max(0, 100 - (avg_complexity - 1) * 10)
            
            # Get coverage score
            coverage_score = coverage_report.get("overall_coverage", 0.0)
            
            # Get standards compliance score
            standards_score = standards_compliance.get("compliance_score", 0.0)
            
            # Calculate weighted overall score
            overall_score = (
                complexity_score * weights["complexity"] +
                coverage_score * weights["coverage"] +
                maintainability_score * weights["maintainability"] +
                standards_score * weights["standards"]
            )
            
            return min(100.0, max(0.0, overall_score))
            
        except Exception as e:
            self.logger.error(f"Failed to calculate overall score: {str(e)}")
            return 0.0
    
    def _generate_recommendations(self, metrics: Dict[str, Any],
                                coverage_report: Dict[str, Any],
                                maintainability_score: float,
                                standards_compliance: Dict[str, Any]) -> List[str]:
        """
        Generate quality improvement recommendations.
        
        Args:
            metrics: Code metrics
            coverage_report: Coverage analysis results
            maintainability_score: Maintainability score
            standards_compliance: Standards compliance results
            
        Returns:
            List[str]: List of recommendations
        """
        recommendations = []
        
        try:
            # Complexity recommendations
            if "cyclomatic_complexity" in metrics:
                avg_complexity = metrics["cyclomatic_complexity"].get("average", 1)
                if avg_complexity > 5:
                    recommendations.append(
                        f"Consider refactoring complex functions (average complexity: {avg_complexity:.1f})"
                    )
            
            # Coverage recommendations
            if coverage_report:
                coverage = coverage_report.get("overall_coverage", 0)
                if coverage < 80:
                    recommendations.append(
                        f"Increase test coverage (current: {coverage:.1f}%, target: 80%+)"
                    )
            
            # Maintainability recommendations
            if maintainability_score < 70:
                recommendations.append(
                    f"Improve code maintainability (current score: {maintainability_score:.1f})"
                )
            
            # Standards compliance recommendations
            if standards_compliance:
                compliance_score = standards_compliance.get("compliance_score", 100)
                if compliance_score < 90:
                    recommendations.append(
                        f"Address coding standards violations (compliance: {compliance_score:.1f}%)"
                    )
                
                violations = standards_compliance.get("violations", [])
                if violations:
                    recommendations.append(
                        f"Fix {len(violations)} coding standards violations"
                    )
            
            # Code size recommendations
            if "lines_of_code" in metrics:
                loc = metrics["lines_of_code"].get("total", 0)
                if loc > 1000:
                    recommendations.append(
                        "Consider breaking large modules into smaller components"
                    )
            
        except Exception as e:
            self.logger.error(f"Failed to generate recommendations: {str(e)}")
            recommendations.append("Unable to generate specific recommendations due to analysis error")
        
        return recommendations
    
    def _collect_issues(self, metrics: Dict[str, Any],
                       coverage_report: Dict[str, Any],
                       maintainability_score: float,
                       standards_compliance: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Collect quality issues from all analysis components.
        
        Args:
            metrics: Code metrics
            coverage_report: Coverage analysis results
            maintainability_score: Maintainability score
            standards_compliance: Standards compliance results
            
        Returns:
            List[Dict[str, Any]]: List of quality issues
        """
        issues = []
        
        try:
            # Complexity issues
            if "cyclomatic_complexity" in metrics:
                max_complexity = metrics["cyclomatic_complexity"].get("maximum", 1)
                if max_complexity > 10:
                    issues.append({
                        "type": "complexity",
                        "severity": "high",
                        "message": f"Function with very high complexity detected (complexity: {max_complexity})",
                        "metric": "cyclomatic_complexity"
                    })
            
            # Coverage issues
            if coverage_report:
                uncovered_lines = coverage_report.get("uncovered_lines", [])
                if len(uncovered_lines) > 0:
                    issues.append({
                        "type": "coverage",
                        "severity": "medium",
                        "message": f"{len(uncovered_lines)} lines not covered by tests",
                        "details": uncovered_lines[:10]  # Show first 10 uncovered lines
                    })
            
            # Maintainability issues
            if maintainability_score < 50:
                issues.append({
                    "type": "maintainability",
                    "severity": "high",
                    "message": f"Low maintainability score: {maintainability_score:.1f}",
                    "metric": "maintainability_index"
                })
            
            # Standards compliance issues
            if standards_compliance:
                violations = standards_compliance.get("violations", [])
                for violation in violations:
                    issues.append({
                        "type": "standards",
                        "severity": violation.get("severity", "medium"),
                        "message": violation.get("message", "Coding standards violation"),
                        "line": violation.get("line"),
                        "rule": violation.get("rule")
                    })
            
        except Exception as e:
            self.logger.error(f"Failed to collect issues: {str(e)}")
            issues.append({
                "type": "analysis_error",
                "severity": "high",
                "message": f"Error collecting quality issues: {str(e)}"
            })
        
        return issues