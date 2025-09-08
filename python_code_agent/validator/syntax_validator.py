"""
Syntax validator for checking generated code.

This module contains the SyntaxValidator class for validating Python code
syntax, structure, and basic correctness using AST parsing.
"""

import ast
import sys
from typing import List, Optional, Set, Dict, Any
from ..models import ValidationResult, SyntaxError as SyntaxErrorModel, Warning, Suggestion
from ..exceptions import ValidationError


class SyntaxValidator:
    """
    Validator for checking syntax and structure of generated code.
    
    Uses Python's AST module to parse and validate code syntax,
    detect structural issues, and provide suggestions for improvement.
    """
    
    def __init__(self):
        """Initialize the syntax validator."""
        self._builtin_modules = set(sys.builtin_module_names)
        self._standard_library_modules = self._get_standard_library_modules()
    
    def validate_syntax(self, code: str) -> ValidationResult:
        """
        Validate the syntax of generated code using AST parsing.
        
        Args:
            code: The code to validate
            
        Returns:
            ValidationResult: Results of the validation including errors,
                            warnings, and suggestions
            
        Raises:
            ValidationError: If validation process fails unexpectedly
        """
        try:
            syntax_errors = []
            warnings = []
            suggestions = []
            
            # Basic syntax validation using AST
            try:
                tree = ast.parse(code)
                is_valid = True
            except SyntaxError as e:
                is_valid = False
                syntax_errors.append(
                    SyntaxErrorModel(
                        line_number=e.lineno or 0,
                        column=e.offset or 0,
                        message=str(e.msg),
                        error_type="SyntaxError"
                    )
                )
                # Return early if syntax is invalid
                return ValidationResult(
                    is_valid=is_valid,
                    syntax_errors=syntax_errors,
                    warnings=warnings,
                    suggestions=suggestions
                )
            
            # Perform additional structural checks if syntax is valid
            if is_valid:
                warnings.extend(self._check_code_structure(tree))
                suggestions.extend(self._generate_suggestions(tree, code))
            
            return ValidationResult(
                is_valid=is_valid,
                syntax_errors=syntax_errors,
                warnings=warnings,
                suggestions=suggestions,
                performance_score=self._calculate_performance_score(tree) if is_valid else 0.0,
                maintainability_score=self._calculate_maintainability_score(tree, code) if is_valid else 0.0
            )
            
        except Exception as e:
            code_snippet = ""
            if code is not None:
                code_snippet = code[:200] + "..." if len(code) > 200 else code
            raise ValidationError(
                f"Validation process failed: {str(e)}",
                validation_type="syntax_validation",
                code_snippet=code_snippet
            )
    
    def verify_structure(self, code: str) -> bool:
        """
        Verify the overall structure of the code.
        
        Checks for proper indentation, balanced brackets, and
        basic structural integrity.
        
        Args:
            code: The code to verify
            
        Returns:
            bool: True if structure is valid, False otherwise
        """
        try:
            # Try to parse the code
            ast.parse(code)
            
            # Additional structural checks
            lines = code.split('\n')
            
            # Check for balanced brackets
            if not self._check_balanced_brackets(code):
                return False
            
            # Check for proper indentation consistency
            if not self._check_indentation_consistency(lines):
                return False
            
            return True
            
        except SyntaxError:
            return False
        except Exception:
            return False
    
    def _check_code_structure(self, tree: ast.AST) -> List[Warning]:
        """
        Check the AST for structural issues and generate warnings.
        
        Args:
            tree: The AST to analyze
            
        Returns:
            List[Warning]: List of structural warnings
        """
        warnings = []
        
        # Check for empty functions/classes
        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                if len(node.body) == 1 and isinstance(node.body[0], ast.Pass):
                    warnings.append(Warning(
                        line_number=node.lineno,
                        message=f"Function '{node.name}' contains only 'pass' statement",
                        warning_type="empty_function",
                        severity="low"
                    ))
            
            elif isinstance(node, ast.ClassDef):
                if len(node.body) == 1 and isinstance(node.body[0], ast.Pass):
                    warnings.append(Warning(
                        line_number=node.lineno,
                        message=f"Class '{node.name}' contains only 'pass' statement",
                        warning_type="empty_class",
                        severity="low"
                    ))
        
        return warnings
    
    def _generate_suggestions(self, tree: ast.AST, code: str) -> List[Suggestion]:
        """
        Generate suggestions for code improvement.
        
        Args:
            tree: The AST to analyze
            code: The original code string
            
        Returns:
            List[Suggestion]: List of improvement suggestions
        """
        suggestions = []
        lines = code.split('\n')
        
        # Check for missing docstrings
        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                if not ast.get_docstring(node):
                    suggestions.append(Suggestion(
                        line_number=node.lineno,
                        message=f"Consider adding a docstring to {node.__class__.__name__.lower()} '{node.name}'",
                        suggestion_type="documentation",
                        priority=2
                    ))
        
        # Check for long lines (PEP 8 recommends 79 characters)
        for i, line in enumerate(lines, 1):
            if len(line) > 79:
                suggestions.append(Suggestion(
                    line_number=i,
                    message="Line exceeds 79 characters (PEP 8 recommendation)",
                    suggestion_type="style",
                    priority=1
                ))
        
        return suggestions
    
    def _check_balanced_brackets(self, code: str) -> bool:
        """
        Check if brackets are properly balanced in the code.
        
        Args:
            code: The code to check
            
        Returns:
            bool: True if brackets are balanced
        """
        stack = []
        bracket_pairs = {'(': ')', '[': ']', '{': '}'}
        
        in_string = False
        string_char = None
        escape_next = False
        
        for char in code:
            if escape_next:
                escape_next = False
                continue
                
            if char == '\\':
                escape_next = True
                continue
            
            if char in ['"', "'"]:
                if not in_string:
                    in_string = True
                    string_char = char
                elif char == string_char:
                    in_string = False
                    string_char = None
                continue
            
            if in_string:
                continue
            
            if char in bracket_pairs:
                stack.append(char)
            elif char in bracket_pairs.values():
                if not stack:
                    return False
                last_open = stack.pop()
                if bracket_pairs[last_open] != char:
                    return False
        
        return len(stack) == 0
    
    def _check_indentation_consistency(self, lines: List[str]) -> bool:
        """
        Check for consistent indentation in the code.
        
        Args:
            lines: List of code lines
            
        Returns:
            bool: True if indentation is consistent
        """
        indent_type = None  # 'spaces' or 'tabs'
        indent_size = None
        
        for line in lines:
            if not line.strip():  # Skip empty lines
                continue
            
            # Count leading whitespace
            leading_spaces = len(line) - len(line.lstrip(' '))
            leading_tabs = len(line) - len(line.lstrip('\t'))
            
            if leading_spaces > 0 and leading_tabs > 0:
                return False  # Mixed tabs and spaces
            
            if leading_spaces > 0:
                if indent_type is None:
                    indent_type = 'spaces'
                elif indent_type != 'spaces':
                    return False
                
                if indent_size is None and leading_spaces > 0:
                    indent_size = leading_spaces
            
            elif leading_tabs > 0:
                if indent_type is None:
                    indent_type = 'tabs'
                elif indent_type != 'tabs':
                    return False
        
        return True
    
    def _calculate_performance_score(self, tree: ast.AST) -> float:
        """
        Calculate a basic performance score for the code.
        
        Args:
            tree: The AST to analyze
            
        Returns:
            float: Performance score between 0.0 and 1.0
        """
        score = 1.0
        
        # Check for potential performance issues
        for node in ast.walk(tree):
            # Nested loops reduce score
            if isinstance(node, (ast.For, ast.While)):
                for child in ast.walk(node):
                    if isinstance(child, (ast.For, ast.While)) and child != node:
                        score -= 0.1
        
        return max(0.0, min(1.0, score))
    
    def _calculate_maintainability_score(self, tree: ast.AST, code: str) -> float:
        """
        Calculate a basic maintainability score for the code.
        
        Args:
            tree: The AST to analyze
            code: The original code string
            
        Returns:
            float: Maintainability score between 0.0 and 1.0
        """
        score = 1.0
        
        # Check for docstrings
        functions_with_docstrings = 0
        total_functions = 0
        
        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                total_functions += 1
                if ast.get_docstring(node):
                    functions_with_docstrings += 1
        
        if total_functions > 0:
            docstring_ratio = functions_with_docstrings / total_functions
            score = docstring_ratio * 0.5 + 0.5  # Weight docstrings as 50% of score
        
        # Check line length compliance
        lines = code.split('\n')
        long_lines = sum(1 for line in lines if len(line) > 79)
        if lines:
            line_compliance = 1.0 - (long_lines / len(lines))
            score = (score + line_compliance) / 2
        
        return max(0.0, min(1.0, score))
    
    def check_imports(self, code: str) -> List[str]:
        """
        Check import statements in the code for issues.
        
        Validates import statements, checks for missing dependencies,
        and detects circular dependency patterns.
        
        Args:
            code: The code to check
            
        Returns:
            List[str]: List of import issues found
            
        Raises:
            ValidationError: If import checking process fails
        """
        try:
            issues = []
            
            # Parse the code to get AST
            try:
                tree = ast.parse(code)
            except SyntaxError:
                issues.append("Cannot check imports: code has syntax errors")
                return issues
            
            # Extract all import statements
            imports = self._extract_imports(tree)
            
            # Check for import issues
            issues.extend(self._check_import_availability(imports))
            issues.extend(self._check_circular_dependencies(imports, code))
            issues.extend(self._check_import_style(imports))
            
            return issues
            
        except Exception as e:
            code_snippet = ""
            if code is not None:
                code_snippet = code[:200] + "..." if len(code) > 200 else code
            raise ValidationError(
                f"Import checking failed: {str(e)}",
                validation_type="import_validation",
                code_snippet=code_snippet
            )
    
    def _extract_imports(self, tree: ast.AST) -> List[Dict[str, Any]]:
        """
        Extract import information from AST.
        
        Args:
            tree: The AST to analyze
            
        Returns:
            List[Dict[str, Any]]: List of import information dictionaries
        """
        imports = []
        
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    imports.append({
                        'type': 'import',
                        'module': alias.name,
                        'name': None,  # Regular imports don't have a specific name
                        'alias': alias.asname,
                        'line': node.lineno,
                        'level': 0,
                        'is_from_import': False
                    })
            
            elif isinstance(node, ast.ImportFrom):
                module = node.module or ''
                for alias in node.names:
                    imports.append({
                        'type': 'from_import',
                        'module': module,
                        'name': alias.name,
                        'alias': alias.asname,
                        'line': node.lineno,
                        'level': node.level,
                        'is_from_import': True
                    })
        
        return imports
    
    def _check_import_availability(self, imports: List[Dict[str, Any]]) -> List[str]:
        """
        Check if imported modules are available.
        
        Args:
            imports: List of import information
            
        Returns:
            List[str]: List of availability issues
        """
        issues = []
        
        for imp in imports:
            module_name = imp['module']
            
            # Skip relative imports and empty modules
            if not module_name or module_name.startswith('.'):
                continue
            
            # Get the top-level module name
            top_level_module = module_name.split('.')[0]
            
            # Check if it's a standard library module
            if top_level_module in self._standard_library_modules:
                continue
            
            # Check if it's a builtin module
            if top_level_module in self._builtin_modules:
                continue
            
            # Try to import the module to check availability
            try:
                __import__(top_level_module)
            except ImportError:
                issues.append(
                    f"Line {imp['line']}: Module '{module_name}' not found or not installed"
                )
            except Exception as e:
                issues.append(
                    f"Line {imp['line']}: Error importing '{module_name}': {str(e)}"
                )
        
        return issues
    
    def _check_circular_dependencies(self, imports: List[Dict[str, Any]], code: str) -> List[str]:
        """
        Check for potential circular dependency issues.
        
        Args:
            imports: List of import information
            code: The original code string
            
        Returns:
            List[str]: List of circular dependency issues
        """
        issues = []
        
        # Extract module names that might be defined in this code
        try:
            tree = ast.parse(code)
            defined_modules = set()
            
            # Look for module-level definitions that might be imported elsewhere
            for node in ast.walk(tree):
                if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                    defined_modules.add(node.name)
        
        except SyntaxError:
            return issues  # Can't analyze if syntax is invalid
        
        # Check for potential circular imports
        imported_modules = {imp['module'].split('.')[0] for imp in imports if imp['module']}
        
        # This is a basic check - in a real system, you'd want more sophisticated analysis
        for module in imported_modules:
            if module in defined_modules:
                issues.append(
                    f"Potential circular dependency: importing '{module}' while defining similar names"
                )
        
        return issues
    
    def _check_import_style(self, imports: List[Dict[str, Any]]) -> List[str]:
        """
        Check import statements for style issues.
        
        Args:
            imports: List of import information
            
        Returns:
            List[str]: List of style issues
        """
        issues = []
        
        # Group imports by line and type for analysis
        import_lines = {}
        for imp in imports:
            line = imp['line']
            if line not in import_lines:
                import_lines[line] = {'regular': [], 'from': []}
            
            if imp['is_from_import']:
                import_lines[line]['from'].append(imp)
            else:
                import_lines[line]['regular'].append(imp)
        
        # Check for style issues
        for line, line_imports in import_lines.items():
            # Check for multiple regular imports on one line (not recommended)
            if len(line_imports['regular']) > 1:
                modules = [imp['module'] for imp in line_imports['regular']]
                issues.append(
                    f"Line {line}: Multiple imports on one line: {', '.join(modules)}. "
                    "Consider separating into individual import statements."
                )
            
            # Check for wildcard imports
            all_imports = line_imports['regular'] + line_imports['from']
            for imp in all_imports:
                if imp.get('name') == '*':
                    issues.append(
                        f"Line {line}: Wildcard import from '{imp['module']}' is not recommended. "
                        "Import specific names instead."
                    )
        
        return issues
    
    def _get_standard_library_modules(self) -> Set[str]:
        """
        Get a set of standard library module names.
        
        Returns:
            Set[str]: Set of standard library module names
        """
        # This is a basic set of common standard library modules
        # In a production system, this could be more comprehensive
        return {
            'os', 'sys', 'json', 'datetime', 'time', 'math', 'random',
            'collections', 'itertools', 'functools', 'operator', 'typing',
            'pathlib', 'urllib', 'http', 'email', 'html', 'xml', 'csv',
            'sqlite3', 'logging', 'unittest', 'doctest', 'argparse',
            'configparser', 'tempfile', 'shutil', 'glob', 'fnmatch',
            'linecache', 'pickle', 'copyreg', 'copy', 'pprint', 'reprlib',
            'enum', 'numbers', 'cmath', 'decimal', 'fractions', 'statistics',
            'array', 'weakref', 'types', 'gc', 'inspect', 'site', 'io',
            'contextlib', 'abc', 'atexit', 'traceback', 'warnings', 'keyword',
            'heapq', 'bisect', 'queue', 'threading', 'multiprocessing',
            'subprocess', 'socket', 'ssl', 'hashlib', 'hmac', 'secrets',
            'string', 're', 'difflib', 'textwrap', 'unicodedata', 'stringprep',
            'readline', 'rlcompleter', 'struct', 'codecs'
        }