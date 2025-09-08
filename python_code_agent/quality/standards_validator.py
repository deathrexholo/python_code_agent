"""
Coding standards validation module.

This module provides comprehensive validation of coding standards compliance
including PEP 8 style guidelines, naming conventions, and custom coding standards.
"""

import ast
import re
import logging
from typing import Dict, Any, List, Optional
from dataclasses import dataclass

from ..models import CodingStandards


@dataclass
class StandardsViolation:
    """Represents a coding standards violation."""
    rule: str
    message: str
    line: Optional[int] = None
    column: Optional[int] = None
    severity: str = "medium"  # "low", "medium", "high"
    suggestion: Optional[str] = None


class StandardsValidator:
    """
    Validates coding standards compliance for Python code.
    
    This class provides comprehensive validation including:
    - PEP 8 style guidelines
    - Naming conventions
    - Code structure standards
    - Custom coding standards
    """
    
    def __init__(self, coding_standards: Optional[CodingStandards] = None):
        """
        Initialize the standards validator.
        
        Args:
            coding_standards: Coding standards configuration
        """
        self.logger = logging.getLogger(__name__)
        self.standards = coding_standards or CodingStandards()
    
    def validate_compliance(self, source_code: str) -> Dict[str, Any]:
        """
        Validate coding standards compliance for the source code.
        
        Args:
            source_code: Python source code to validate
            
        Returns:
            Dict[str, Any]: Comprehensive compliance validation results
        """
        try:
            self.logger.info("Validating coding standards compliance")
            
            # Parse the source code
            tree = ast.parse(source_code)
            lines = source_code.split('\n')
            
            # Collect all violations
            violations = []
            
            # Validate different aspects
            violations.extend(self._validate_line_length(lines))
            violations.extend(self._validate_indentation(lines))
            violations.extend(self._validate_imports(tree, lines))
            violations.extend(self._validate_naming_conventions(tree))
            violations.extend(self._validate_blank_lines(lines))
            violations.extend(self._validate_quotes(lines))
            violations.extend(self._validate_whitespace(lines))
            violations.extend(self._validate_docstrings(tree))
            violations.extend(self._validate_comments(lines))
            
            # Calculate compliance score
            compliance_score = self._calculate_compliance_score(violations, len(lines))
            
            # Categorize violations by severity
            violations_by_severity = self._categorize_violations(violations)
            
            # Generate compliance report
            compliance_report = {
                "compliance_score": compliance_score,
                "total_violations": len(violations),
                "violations": [self._violation_to_dict(v) for v in violations],
                "violations_by_severity": violations_by_severity,
                "standards_applied": self._get_applied_standards(),
                "recommendations": self._generate_compliance_recommendations(violations),
                "summary": self._generate_compliance_summary(violations, compliance_score)
            }
            
            self.logger.debug(f"Standards validation completed. Compliance score: {compliance_score:.1f}%")
            return compliance_report
            
        except Exception as e:
            self.logger.error(f"Standards validation failed: {str(e)}")
            return {
                "error": f"Standards validation failed: {str(e)}",
                "compliance_score": 0.0,
                "total_violations": 0,
                "violations": []
            }
    
    def _validate_line_length(self, lines: List[str]) -> List[StandardsViolation]:
        """
        Validate line length compliance.
        
        Args:
            lines: Source code lines
            
        Returns:
            List[StandardsViolation]: Line length violations
        """
        violations = []
        max_length = self.standards.max_line_length
        
        for i, line in enumerate(lines, 1):
            if len(line) > max_length:
                violations.append(StandardsViolation(
                    rule="E501",
                    message=f"Line too long ({len(line)} > {max_length} characters)",
                    line=i,
                    severity="medium",
                    suggestion=f"Break line into multiple lines or refactor to reduce length"
                ))
        
        return violations
    
    def _validate_indentation(self, lines: List[str]) -> List[StandardsViolation]:
        """
        Validate indentation compliance.
        
        Args:
            lines: Source code lines
            
        Returns:
            List[StandardsViolation]: Indentation violations
        """
        violations = []
        expected_indent = self.standards.indent_size
        use_tabs = self.standards.use_tabs
        
        for i, line in enumerate(lines, 1):
            if not line.strip():
                continue
            
            # Count leading whitespace
            leading_spaces = len(line) - len(line.lstrip(' '))
            leading_tabs = len(line) - len(line.lstrip('\t'))
            
            # Check for mixed tabs and spaces
            if leading_spaces > 0 and leading_tabs > 0:
                violations.append(StandardsViolation(
                    rule="E101",
                    message="Indentation contains mixed spaces and tabs",
                    line=i,
                    severity="high",
                    suggestion="Use either spaces or tabs consistently for indentation"
                ))
            
            # Check indentation style
            if use_tabs and leading_spaces > 0:
                violations.append(StandardsViolation(
                    rule="W191",
                    message="Indentation contains spaces instead of tabs",
                    line=i,
                    severity="medium",
                    suggestion="Use tabs for indentation as configured"
                ))
            elif not use_tabs and leading_tabs > 0:
                violations.append(StandardsViolation(
                    rule="W191",
                    message="Indentation contains tabs instead of spaces",
                    line=i,
                    severity="medium",
                    suggestion="Use spaces for indentation as configured"
                ))
            
            # Check indentation level (for spaces)
            if not use_tabs and leading_spaces > 0 and leading_spaces % expected_indent != 0:
                violations.append(StandardsViolation(
                    rule="E111",
                    message=f"Indentation is not a multiple of {expected_indent}",
                    line=i,
                    severity="medium",
                    suggestion=f"Use {expected_indent} spaces per indentation level"
                ))
        
        return violations
    
    def _validate_imports(self, tree: ast.AST, lines: List[str]) -> List[StandardsViolation]:
        """
        Validate import statement compliance.
        
        Args:
            tree: AST of the source code
            lines: Source code lines
            
        Returns:
            List[StandardsViolation]: Import violations
        """
        violations = []
        imports = []
        
        class ImportVisitor(ast.NodeVisitor):
            def visit_Import(self, node):
                for alias in node.names:
                    imports.append({
                        "type": "import",
                        "module": alias.name,
                        "line": node.lineno,
                        "alias": alias.asname
                    })
            
            def visit_ImportFrom(self, node):
                imports.append({
                    "type": "from_import",
                    "module": node.module,
                    "line": node.lineno,
                    "names": [alias.name for alias in node.names],
                    "level": node.level
                })
        
        visitor = ImportVisitor()
        visitor.visit(tree)
        
        # Check import organization
        if imports:
            # Check for imports after non-import statements
            first_non_import_line = None
            for i, line in enumerate(lines, 1):
                stripped = line.strip()
                if (stripped and 
                    not stripped.startswith('#') and 
                    not stripped.startswith('"""') and
                    not stripped.startswith("'''") and
                    not stripped.startswith('import') and
                    not stripped.startswith('from ')):
                    first_non_import_line = i
                    break
            
            if first_non_import_line:
                for imp in imports:
                    if imp["line"] > first_non_import_line:
                        violations.append(StandardsViolation(
                            rule="E402",
                            message="Module level import not at top of file",
                            line=imp["line"],
                            severity="medium",
                            suggestion="Move imports to the top of the file"
                        ))
            
            # Check for multiple imports on one line
            for imp in imports:
                if imp["type"] == "import" and "," in lines[imp["line"] - 1]:
                    violations.append(StandardsViolation(
                        rule="E401",
                        message="Multiple imports on one line",
                        line=imp["line"],
                        severity="low",
                        suggestion="Put each import on a separate line"
                    ))
        
        return violations
    
    def _validate_naming_conventions(self, tree: ast.AST) -> List[StandardsViolation]:
        """
        Validate naming convention compliance.
        
        Args:
            tree: AST of the source code
            
        Returns:
            List[StandardsViolation]: Naming convention violations
        """
        violations = []
        naming_rules = self.standards.naming_convention
        
        class NamingVisitor(ast.NodeVisitor):
            def visit_FunctionDef(self, node):
                expected_style = naming_rules.get("function", "snake_case")
                if not self._check_naming_style(node.name, expected_style):
                    violations.append(StandardsViolation(
                        rule="N802",
                        message=f"Function name '{node.name}' should be {expected_style}",
                        line=node.lineno,
                        severity="medium",
                        suggestion=f"Rename to follow {expected_style} convention"
                    ))
                self.generic_visit(node)
            
            def visit_AsyncFunctionDef(self, node):
                self.visit_FunctionDef(node)
            
            def visit_ClassDef(self, node):
                expected_style = naming_rules.get("class", "PascalCase")
                if not self._check_naming_style(node.name, expected_style):
                    violations.append(StandardsViolation(
                        rule="N801",
                        message=f"Class name '{node.name}' should be {expected_style}",
                        line=node.lineno,
                        severity="medium",
                        suggestion=f"Rename to follow {expected_style} convention"
                    ))
                self.generic_visit(node)
            
            def visit_Name(self, node):
                if isinstance(node.ctx, ast.Store):
                    # Check if it's a constant (all uppercase)
                    if node.id.isupper():
                        expected_style = naming_rules.get("constant", "UPPER_CASE")
                        if not self._check_naming_style(node.id, expected_style):
                            violations.append(StandardsViolation(
                                rule="N803",
                                message=f"Constant '{node.id}' should be {expected_style}",
                                line=getattr(node, 'lineno', None),
                                severity="low",
                                suggestion=f"Rename to follow {expected_style} convention"
                            ))
                    else:
                        expected_style = naming_rules.get("variable", "snake_case")
                        if not self._check_naming_style(node.id, expected_style):
                            violations.append(StandardsViolation(
                                rule="N806",
                                message=f"Variable '{node.id}' should be {expected_style}",
                                line=getattr(node, 'lineno', None),
                                severity="low",
                                suggestion=f"Rename to follow {expected_style} convention"
                            ))
            
            def _check_naming_style(self, name: str, style: str) -> bool:
                """Check if name follows the specified naming style."""
                if style == "snake_case":
                    return re.match(r'^[a-z_][a-z0-9_]*$', name) is not None
                elif style == "PascalCase":
                    return re.match(r'^[A-Z][a-zA-Z0-9]*$', name) is not None
                elif style == "camelCase":
                    return re.match(r'^[a-z][a-zA-Z0-9]*$', name) is not None
                elif style == "UPPER_CASE":
                    return re.match(r'^[A-Z_][A-Z0-9_]*$', name) is not None
                return True
        
        visitor = NamingVisitor()
        visitor.visit(tree)
        
        return violations
    
    def _validate_blank_lines(self, lines: List[str]) -> List[StandardsViolation]:
        """
        Validate blank line usage compliance.
        
        Args:
            lines: Source code lines
            
        Returns:
            List[StandardsViolation]: Blank line violations
        """
        violations = []
        
        # Check for blank lines after imports
        import_end_line = None
        for i, line in enumerate(lines):
            if line.strip().startswith(('import ', 'from ')):
                import_end_line = i
        
        if import_end_line is not None:
            expected_blank_lines = self.standards.blank_lines_after_imports
            actual_blank_lines = 0
            
            for i in range(import_end_line + 1, min(len(lines), import_end_line + expected_blank_lines + 2)):
                if not lines[i].strip():
                    actual_blank_lines += 1
                else:
                    break
            
            if actual_blank_lines < expected_blank_lines:
                violations.append(StandardsViolation(
                    rule="E302",
                    message=f"Expected {expected_blank_lines} blank lines after imports, found {actual_blank_lines}",
                    line=import_end_line + 1,
                    severity="low",
                    suggestion=f"Add {expected_blank_lines - actual_blank_lines} more blank lines"
                ))
        
        return violations
    
    def _validate_quotes(self, lines: List[str]) -> List[StandardsViolation]:
        """
        Validate quote style compliance.
        
        Args:
            lines: Source code lines
            
        Returns:
            List[StandardsViolation]: Quote style violations
        """
        violations = []
        expected_quote = '"' if self.standards.quote_style == "double" else "'"
        
        for i, line in enumerate(lines, 1):
            # Simple check for string literals (not comprehensive)
            if "'" in line or '"' in line:
                # Count quotes (simplified approach)
                single_quotes = line.count("'")
                double_quotes = line.count('"')
                
                if self.standards.quote_style == "double" and single_quotes > double_quotes:
                    violations.append(StandardsViolation(
                        rule="Q000",
                        message="Use double quotes for string literals",
                        line=i,
                        severity="low",
                        suggestion="Replace single quotes with double quotes"
                    ))
                elif self.standards.quote_style == "single" and double_quotes > single_quotes:
                    violations.append(StandardsViolation(
                        rule="Q000",
                        message="Use single quotes for string literals",
                        line=i,
                        severity="low",
                        suggestion="Replace double quotes with single quotes"
                    ))
        
        return violations
    
    def _validate_whitespace(self, lines: List[str]) -> List[StandardsViolation]:
        """
        Validate whitespace usage compliance.
        
        Args:
            lines: Source code lines
            
        Returns:
            List[StandardsViolation]: Whitespace violations
        """
        violations = []
        
        for i, line in enumerate(lines, 1):
            # Check for trailing whitespace
            if line.rstrip() != line:
                violations.append(StandardsViolation(
                    rule="W291",
                    message="Trailing whitespace",
                    line=i,
                    severity="low",
                    suggestion="Remove trailing whitespace"
                ))
            
            # Check for multiple spaces around operators (simplified)
            if re.search(r'\w  +[=+\-*/]|[=+\-*/]  +\w', line):
                violations.append(StandardsViolation(
                    rule="E221",
                    message="Multiple spaces around operator",
                    line=i,
                    severity="low",
                    suggestion="Use single spaces around operators"
                ))
        
        return violations
    
    def _validate_docstrings(self, tree: ast.AST) -> List[StandardsViolation]:
        """
        Validate docstring compliance.
        
        Args:
            tree: AST of the source code
            
        Returns:
            List[StandardsViolation]: Docstring violations
        """
        violations = []
        
        class DocstringVisitor(ast.NodeVisitor):
            def visit_FunctionDef(self, node):
                if not self._has_docstring(node):
                    violations.append(StandardsViolation(
                        rule="D100",
                        message=f"Missing docstring in function '{node.name}'",
                        line=node.lineno,
                        severity="medium",
                        suggestion="Add a docstring describing the function"
                    ))
                self.generic_visit(node)
            
            def visit_AsyncFunctionDef(self, node):
                self.visit_FunctionDef(node)
            
            def visit_ClassDef(self, node):
                if not self._has_docstring(node):
                    violations.append(StandardsViolation(
                        rule="D101",
                        message=f"Missing docstring in class '{node.name}'",
                        line=node.lineno,
                        severity="medium",
                        suggestion="Add a docstring describing the class"
                    ))
                self.generic_visit(node)
            
            def _has_docstring(self, node):
                """Check if node has a docstring."""
                return (node.body and 
                       isinstance(node.body[0], ast.Expr) and 
                       isinstance(node.body[0].value, ast.Constant) and 
                       isinstance(node.body[0].value.value, str))
        
        visitor = DocstringVisitor()
        visitor.visit(tree)
        
        return violations
    
    def _validate_comments(self, lines: List[str]) -> List[StandardsViolation]:
        """
        Validate comment style compliance.
        
        Args:
            lines: Source code lines
            
        Returns:
            List[StandardsViolation]: Comment violations
        """
        violations = []
        
        for i, line in enumerate(lines, 1):
            stripped = line.strip()
            if stripped.startswith('#'):
                # Check for space after #
                if len(stripped) > 1 and stripped[1] != ' ':
                    violations.append(StandardsViolation(
                        rule="E262",
                        message="Inline comment should start with '# '",
                        line=i,
                        severity="low",
                        suggestion="Add space after # in comments"
                    ))
        
        return violations
    
    def _calculate_compliance_score(self, violations: List[StandardsViolation], 
                                  total_lines: int) -> float:
        """
        Calculate overall compliance score.
        
        Args:
            violations: List of violations
            total_lines: Total number of lines in the code
            
        Returns:
            float: Compliance score (0-100)
        """
        if not violations:
            return 100.0
        
        # Weight violations by severity
        severity_weights = {"low": 1, "medium": 3, "high": 5}
        total_weight = sum(severity_weights.get(v.severity, 1) for v in violations)
        
        # Calculate score based on violations per line
        violations_per_line = total_weight / max(1, total_lines)
        
        # Convert to score (0-100)
        score = max(0, 100 - violations_per_line * 50)
        
        return min(100.0, score)
    
    def _categorize_violations(self, violations: List[StandardsViolation]) -> Dict[str, int]:
        """
        Categorize violations by severity.
        
        Args:
            violations: List of violations
            
        Returns:
            Dict[str, int]: Count of violations by severity
        """
        categories = {"low": 0, "medium": 0, "high": 0}
        
        for violation in violations:
            categories[violation.severity] = categories.get(violation.severity, 0) + 1
        
        return categories
    
    def _violation_to_dict(self, violation: StandardsViolation) -> Dict[str, Any]:
        """
        Convert violation to dictionary format.
        
        Args:
            violation: Standards violation
            
        Returns:
            Dict[str, Any]: Violation as dictionary
        """
        return {
            "rule": violation.rule,
            "message": violation.message,
            "line": violation.line,
            "column": violation.column,
            "severity": violation.severity,
            "suggestion": violation.suggestion
        }
    
    def _get_applied_standards(self) -> Dict[str, Any]:
        """
        Get information about applied standards.
        
        Returns:
            Dict[str, Any]: Applied standards configuration
        """
        return {
            "max_line_length": self.standards.max_line_length,
            "indent_size": self.standards.indent_size,
            "use_tabs": self.standards.use_tabs,
            "quote_style": self.standards.quote_style,
            "naming_convention": self.standards.naming_convention,
            "enforce_pep8": self.standards.enforce_pep8
        }
    
    def _generate_compliance_recommendations(self, 
                                           violations: List[StandardsViolation]) -> List[str]:
        """
        Generate recommendations for improving compliance.
        
        Args:
            violations: List of violations
            
        Returns:
            List[str]: List of recommendations
        """
        recommendations = []
        
        # Count violations by type
        violation_counts = {}
        for violation in violations:
            rule_type = violation.rule[:1]  # First character of rule (E, W, N, D, Q)
            violation_counts[rule_type] = violation_counts.get(rule_type, 0) + 1
        
        # Generate recommendations based on violation patterns
        if violation_counts.get("E", 0) > 5:
            recommendations.append("Consider using an auto-formatter like black or autopep8")
        
        if violation_counts.get("N", 0) > 0:
            recommendations.append("Review and standardize naming conventions across the codebase")
        
        if violation_counts.get("D", 0) > 0:
            recommendations.append("Add comprehensive docstrings to improve code documentation")
        
        if violation_counts.get("W", 0) > 0:
            recommendations.append("Clean up whitespace and formatting issues")
        
        if len(violations) > 20:
            recommendations.append("Consider integrating a linter into your development workflow")
        
        return recommendations
    
    def _generate_compliance_summary(self, violations: List[StandardsViolation], 
                                   compliance_score: float) -> str:
        """
        Generate a summary of compliance results.
        
        Args:
            violations: List of violations
            compliance_score: Overall compliance score
            
        Returns:
            str: Compliance summary
        """
        if compliance_score >= 90:
            return f"Excellent compliance ({compliance_score:.1f}%) with {len(violations)} minor issues"
        elif compliance_score >= 70:
            return f"Good compliance ({compliance_score:.1f}%) with {len(violations)} issues to address"
        elif compliance_score >= 50:
            return f"Fair compliance ({compliance_score:.1f}%) with {len(violations)} issues requiring attention"
        else:
            return f"Poor compliance ({compliance_score:.1f}%) with {len(violations)} issues needing immediate attention"