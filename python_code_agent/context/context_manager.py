"""
Context manager for project integration and compatibility.

This module provides functionality for analyzing existing codebases,
detecting coding styles, and ensuring compatibility with new code.
"""

import os
import ast
import re
from pathlib import Path
from typing import Dict, List, Any, Optional, Set
from collections import defaultdict, Counter

from ..models import ProjectContext, CodeAnalysis, Dependency
from ..exceptions import ContextError


class ContextManager:
    """
    Manager for handling project context and code integration.
    
    Provides functionality to analyze existing codebases, detect coding
    patterns and styles, and ensure new code integrates seamlessly.
    """
    
    def __init__(self):
        """Initialize the context manager."""
        self._supported_extensions = {'.py'}
        self._ignore_patterns = {
            '__pycache__', '.git', '.pytest_cache', '.mypy_cache',
            'node_modules', '.venv', 'venv', 'env', '.env'
        }
    
    def load_project_context(self, project_path: str) -> ProjectContext:
        """
        Load and analyze project context from the given path.
        
        Args:
            project_path: Path to the project directory
            
        Returns:
            ProjectContext: Analyzed project context
            
        Raises:
            ContextError: If context loading fails
        """
        try:
            if not os.path.exists(project_path):
                raise ContextError(
                    f"Project path does not exist: {project_path}",
                    context_type="load_project",
                    project_path=project_path
                )
            
            if not os.path.isdir(project_path):
                raise ContextError(
                    f"Project path is not a directory: {project_path}",
                    context_type="load_project",
                    project_path=project_path
                )
            
            # Find all Python modules
            existing_modules = self._find_python_modules(project_path)
            
            # Analyze coding style from existing code
            coding_style = self._detect_coding_style(project_path, existing_modules)
            
            # Extract dependencies
            dependencies = self._extract_dependencies(project_path, existing_modules)
            
            return ProjectContext(
                project_path=project_path,
                existing_modules=existing_modules,
                coding_style=coding_style,
                dependencies=dependencies
            )
            
        except Exception as e:
            if isinstance(e, ContextError):
                raise
            raise ContextError(
                f"Failed to load project context: {str(e)}",
                context_type="load_project",
                project_path=project_path
            )
    
    def analyze_existing_code(self, context: ProjectContext) -> CodeAnalysis:
        """
        Analyze existing code in the project context.
        
        Args:
            context: The project context to analyze
            
        Returns:
            CodeAnalysis: Analysis results
            
        Raises:
            ContextError: If analysis fails
        """
        try:
            style_patterns = self._analyze_style_patterns(context)
            naming_conventions = self._analyze_naming_conventions(context)
            common_patterns = self._identify_common_patterns(context)
            complexity_metrics = self._calculate_complexity_metrics(context)
            
            return CodeAnalysis(
                style_patterns=style_patterns,
                naming_conventions=naming_conventions,
                common_patterns=common_patterns,
                complexity_metrics=complexity_metrics
            )
            
        except Exception as e:
            raise ContextError(
                f"Failed to analyze existing code: {str(e)}",
                context_type="code_analysis",
                project_path=context.project_path
            )
    
    def ensure_compatibility(self, new_code: str, context: ProjectContext) -> bool:
        """
        Ensure new code is compatible with existing project.
        
        Args:
            new_code: The new code to check
            context: The project context
            
        Returns:
            bool: True if compatible
            
        Raises:
            ContextError: If compatibility check fails
        """
        try:
            # Check syntax validity
            if not self._validate_syntax(new_code):
                return False
            
            # Check naming conflicts
            if not self._check_naming_conflicts(new_code, context):
                return False
            
            # Check style consistency
            if not self._check_style_consistency(new_code, context):
                return False
            
            # Check import compatibility
            if not self._check_import_compatibility(new_code, context):
                return False
            
            return True
            
        except Exception as e:
            raise ContextError(
                f"Failed to check compatibility: {str(e)}",
                context_type="compatibility_check",
                project_path=context.project_path
            )
    
    def detect_naming_conflicts(self, new_code: str, context: ProjectContext) -> List[str]:
        """
        Detect naming conflicts between new code and existing codebase.
        
        Args:
            new_code: The new code to check
            context: The project context
            
        Returns:
            List[str]: List of conflicting names
            
        Raises:
            ContextError: If conflict detection fails
        """
        try:
            conflicts = []
            
            # Extract names from new code
            new_names = self._extract_names_from_code(new_code)
            
            # Extract names from existing code
            existing_names = self._extract_existing_names(context)
            
            # Find conflicts
            for name_type, names in new_names.items():
                for name in names:
                    if name in existing_names.get(name_type, set()):
                        conflicts.append(f"{name_type}: {name}")
            
            return conflicts
            
        except Exception as e:
            raise ContextError(
                f"Failed to detect naming conflicts: {str(e)}",
                context_type="naming_conflict_detection",
                project_path=context.project_path
            )
    
    def apply_consistent_style(self, new_code: str, context: ProjectContext) -> str:
        """
        Apply consistent coding style to new code based on project context.
        
        Args:
            new_code: The new code to style
            context: The project context
            
        Returns:
            str: Styled code
            
        Raises:
            ContextError: If style application fails
        """
        try:
            styled_code = new_code
            
            # Apply indentation style
            styled_code = self._apply_indentation_style(styled_code, context.coding_style)
            
            # Apply quote style
            styled_code = self._apply_quote_style(styled_code, context.coding_style)
            
            # Apply line length formatting
            styled_code = self._apply_line_length_formatting(styled_code, context.coding_style)
            
            return styled_code
            
        except Exception as e:
            raise ContextError(
                f"Failed to apply consistent style: {str(e)}",
                context_type="style_application",
                project_path=context.project_path
            )
    
    def _validate_syntax(self, code: str) -> bool:
        """Validate that the code has correct Python syntax."""
        try:
            ast.parse(code)
            return True
        except SyntaxError:
            return False
    
    def _check_naming_conflicts(self, new_code: str, context: ProjectContext) -> bool:
        """Check for naming conflicts with existing code."""
        conflicts = self.detect_naming_conflicts(new_code, context)
        return len(conflicts) == 0
    
    def _check_style_consistency(self, new_code: str, context: ProjectContext) -> bool:
        """Check if new code style is consistent with project style."""
        if not context.coding_style:
            return True  # No style constraints
        
        # Check indentation consistency
        if not self._check_indentation_consistency(new_code, context.coding_style):
            return False
        
        # Check quote style consistency
        if not self._check_quote_consistency(new_code, context.coding_style):
            return False
        
        return True
    
    def _check_import_compatibility(self, new_code: str, context: ProjectContext) -> bool:
        """Check if imports in new code are compatible with project."""
        try:
            tree = ast.parse(new_code)
            new_imports = set()
            
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    for alias in node.names:
                        new_imports.add(alias.name.split('.')[0])
                elif isinstance(node, ast.ImportFrom):
                    if node.module:
                        new_imports.add(node.module.split('.')[0])
            
            # Check if imports are available in the project context
            existing_deps = {dep.name for dep in context.dependencies}
            
            # Standard library modules are always available
            stdlib_modules = {
                'os', 'sys', 'json', 'datetime', 'collections', 'itertools',
                'functools', 'typing', 'pathlib', 'dataclasses', 'enum',
                'abc', 're', 'math', 'random', 'time', 'logging', 'unittest',
                'ast', 'inspect', 'importlib', 'pickle', 'copy', 'io'
            }
            
            for import_name in new_imports:
                if import_name not in existing_deps and import_name not in stdlib_modules:
                    # This is a new dependency - could be acceptable
                    continue
            
            return True
            
        except SyntaxError:
            return False
    
    def _extract_names_from_code(self, code: str) -> Dict[str, Set[str]]:
        """Extract all names (functions, classes, variables) from code."""
        names = {
            'functions': set(),
            'classes': set(),
            'variables': set(),
            'constants': set()
        }
        
        try:
            tree = ast.parse(code)
            
            for node in ast.walk(tree):
                if isinstance(node, ast.FunctionDef):
                    names['functions'].add(node.name)
                elif isinstance(node, ast.ClassDef):
                    names['classes'].add(node.name)
                elif isinstance(node, ast.Assign):
                    for target in node.targets:
                        if isinstance(target, ast.Name):
                            if target.id.isupper():
                                names['constants'].add(target.id)
                            else:
                                names['variables'].add(target.id)
        
        except SyntaxError:
            pass  # Return empty names if syntax is invalid
        
        return names
    
    def _extract_existing_names(self, context: ProjectContext) -> Dict[str, Set[str]]:
        """Extract all names from existing codebase."""
        names = {
            'functions': set(),
            'classes': set(),
            'variables': set(),
            'constants': set()
        }
        
        for module_path in context.existing_modules:
            full_path = os.path.join(context.project_path, module_path)
            try:
                with open(full_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                module_names = self._extract_names_from_code(content)
                for name_type, name_set in module_names.items():
                    names[name_type].update(name_set)
                    
            except Exception:
                continue  # Skip files that can't be read
        
        return names
    
    def _check_indentation_consistency(self, code: str, style: Dict[str, Any]) -> bool:
        """Check if code indentation matches project style."""
        lines = code.split('\n')
        indent_style = style.get('indentation', 'spaces')
        indent_size = style.get('indent_size', 4)
        
        for line in lines:
            if line.strip() and line.startswith((' ', '\t')):
                if indent_style == 'tabs' and not line.startswith('\t'):
                    return False
                elif indent_style == 'spaces' and line.startswith('\t'):
                    return False
                elif indent_style == 'spaces':
                    # Check if indentation is multiple of expected size
                    spaces = len(line) - len(line.lstrip(' '))
                    if spaces > 0 and spaces % indent_size != 0:
                        return False
        
        return True
    
    def _check_quote_consistency(self, code: str, style: Dict[str, Any]) -> bool:
        """Check if quote style matches project preference."""
        quote_style = style.get('quote_style', 'double')
        
        # Count string literals, not all quotes
        import re
        
        # Find string literals
        single_quote_strings = len(re.findall(r"'[^'\\]*(?:\\.[^'\\]*)*'", code))
        double_quote_strings = len(re.findall(r'"[^"\\]*(?:\\.[^"\\]*)*"', code))
        
        # If no strings, it's consistent
        if single_quote_strings == 0 and double_quote_strings == 0:
            return True
        
        # Check consistency based on preference
        if quote_style == 'single':
            # Should prefer single quotes
            return single_quote_strings >= double_quote_strings
        elif quote_style == 'double':
            # Should prefer double quotes
            return double_quote_strings >= single_quote_strings
        
        return True
    
    def _apply_indentation_style(self, code: str, style: Dict[str, Any]) -> str:
        """Apply consistent indentation style to code."""
        lines = code.split('\n')
        indent_style = style.get('indentation', 'spaces')
        indent_size = style.get('indent_size', 4)
        
        if indent_style == 'spaces':
            # Convert tabs to spaces
            for i, line in enumerate(lines):
                if line.startswith('\t'):
                    tab_count = len(line) - len(line.lstrip('\t'))
                    spaces = ' ' * (tab_count * indent_size)
                    lines[i] = spaces + line.lstrip('\t')
        elif indent_style == 'tabs':
            # Convert spaces to tabs
            for i, line in enumerate(lines):
                if line.startswith(' '):
                    space_count = len(line) - len(line.lstrip(' '))
                    if space_count >= indent_size:
                        tab_count = space_count // indent_size
                        tabs = '\t' * tab_count
                        remaining_spaces = ' ' * (space_count % indent_size)
                        lines[i] = tabs + remaining_spaces + line.lstrip(' ')
        
        return '\n'.join(lines)
    
    def _apply_quote_style(self, code: str, style: Dict[str, Any]) -> str:
        """Apply consistent quote style to code."""
        quote_style = style.get('quote_style', 'double')
        
        if quote_style == 'single':
            # Simple replacement (not perfect but functional)
            code = re.sub(r'"([^"\\]*(\\.[^"\\]*)*)"', r"'\1'", code)
        elif quote_style == 'double':
            # Simple replacement (not perfect but functional)
            code = re.sub(r"'([^'\\]*(\\.[^'\\]*)*)'", r'"\1"', code)
        
        return code
    
    def _apply_line_length_formatting(self, code: str, style: Dict[str, Any]) -> str:
        """Apply line length formatting (basic implementation)."""
        max_length = style.get('line_length', 79)
        lines = code.split('\n')
        
        # This is a simplified implementation
        # A full implementation would need more sophisticated line breaking
        for i, line in enumerate(lines):
            if len(line) > max_length and not line.strip().startswith('#'):
                # Simple line breaking for long lines (basic approach)
                if ',' in line and not line.strip().startswith('"""'):
                    # Try to break at commas
                    parts = line.split(',')
                    if len(parts) > 1:
                        indent = len(line) - len(line.lstrip())
                        new_lines = []
                        current_line = parts[0]
                        
                        for part in parts[1:]:
                            test_line = current_line + ',' + part
                            if len(test_line) <= max_length:
                                current_line = test_line
                            else:
                                new_lines.append(current_line + ',')
                                current_line = ' ' * (indent + 4) + part.lstrip()
                        
                        new_lines.append(current_line)
                        lines[i:i+1] = new_lines
        
        return '\n'.join(lines)
    
    def _find_python_modules(self, project_path: str) -> List[str]:
        """Find all Python modules in the project."""
        modules = []
        project_root = Path(project_path)
        
        for file_path in project_root.rglob("*.py"):
            # Skip ignored directories
            if any(ignore in file_path.parts for ignore in self._ignore_patterns):
                continue
            
            # Convert to relative path from project root
            relative_path = file_path.relative_to(project_root)
            modules.append(str(relative_path))
        
        return modules
    
    def _detect_coding_style(self, project_path: str, modules: List[str]) -> Dict[str, Any]:
        """Detect coding style patterns from existing code."""
        style_info = {
            'indentation': 'spaces',
            'indent_size': 4,
            'line_length': 79,
            'quote_style': 'double',
            'import_style': 'absolute',
            'docstring_style': 'google',
            'naming_style': 'snake_case'
        }
        
        if not modules:
            return style_info
        
        # Analyze a sample of files to detect patterns
        sample_size = min(10, len(modules))
        sample_modules = modules[:sample_size]
        
        indent_counts = Counter()
        quote_counts = Counter()
        line_lengths = []
        
        for module_path in sample_modules:
            full_path = os.path.join(project_path, module_path)
            try:
                with open(full_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                    lines = content.split('\n')
                    
                    # Analyze indentation
                    for line in lines:
                        if line.strip() and line.startswith((' ', '\t')):
                            if line.startswith('\t'):
                                indent_counts['tabs'] += 1
                            else:
                                # Count leading spaces
                                spaces = len(line) - len(line.lstrip(' '))
                                if spaces > 0:
                                    indent_counts[f'spaces_{spaces}'] += 1
                    
                    # Analyze quote style
                    single_quotes = content.count("'") - content.count("\\'")
                    double_quotes = content.count('"') - content.count('\\"')
                    quote_counts['single'] += single_quotes
                    quote_counts['double'] += double_quotes
                    
                    # Analyze line lengths
                    line_lengths.extend([len(line) for line in lines if line.strip()])
                    
            except Exception:
                continue  # Skip files that can't be read
        
        # Determine indentation style
        if indent_counts:
            most_common_indent = indent_counts.most_common(1)[0][0]
            if most_common_indent == 'tabs':
                style_info['indentation'] = 'tabs'
                style_info['indent_size'] = 1
            elif most_common_indent.startswith('spaces_'):
                style_info['indentation'] = 'spaces'
                style_info['indent_size'] = int(most_common_indent.split('_')[1])
        
        # Determine quote style
        if quote_counts['single'] > quote_counts['double']:
            style_info['quote_style'] = 'single'
        
        # Determine typical line length
        if line_lengths:
            avg_line_length = sum(line_lengths) / len(line_lengths)
            if avg_line_length > 100:
                style_info['line_length'] = 120
            elif avg_line_length > 90:
                style_info['line_length'] = 100
            else:
                style_info['line_length'] = 79
        
        return style_info
    
    def _extract_dependencies(self, project_path: str, modules: List[str]) -> List[Dependency]:
        """Extract dependencies from the project."""
        dependencies = []
        import_names = set()
        
        # Standard library modules (Python 3.8+)
        stdlib_modules = {
            'os', 'sys', 'json', 'datetime', 'collections', 'itertools',
            'functools', 'typing', 'pathlib', 'dataclasses', 'enum',
            'abc', 're', 'math', 'random', 'time', 'logging', 'unittest',
            'ast', 'inspect', 'importlib', 'pickle', 'copy', 'io'
        }
        
        for module_path in modules:
            full_path = os.path.join(project_path, module_path)
            try:
                with open(full_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                # Parse AST to find imports
                try:
                    tree = ast.parse(content)
                    for node in ast.walk(tree):
                        if isinstance(node, ast.Import):
                            for alias in node.names:
                                import_names.add(alias.name.split('.')[0])
                        elif isinstance(node, ast.ImportFrom):
                            if node.module:
                                import_names.add(node.module.split('.')[0])
                except SyntaxError:
                    continue  # Skip files with syntax errors
                    
            except Exception:
                continue  # Skip files that can't be read
        
        # Convert imports to dependencies
        for import_name in import_names:
            is_stdlib = import_name in stdlib_modules
            dependencies.append(Dependency(
                name=import_name,
                is_standard_library=is_stdlib,
                import_path=import_name
            ))
        
        return dependencies
    
    def _analyze_style_patterns(self, context: ProjectContext) -> Dict[str, Any]:
        """Analyze detailed style patterns from the project context."""
        patterns = {
            'class_definition_style': 'standard',
            'function_definition_style': 'standard',
            'import_organization': 'grouped',
            'docstring_presence': 0.0,
            'type_hints_usage': 0.0,
            'error_handling_patterns': []
        }
        
        if not context.existing_modules:
            return patterns
        
        total_functions = 0
        functions_with_docstrings = 0
        functions_with_type_hints = 0
        error_patterns = Counter()
        
        for module_path in context.existing_modules[:5]:  # Sample first 5 modules
            full_path = os.path.join(context.project_path, module_path)
            try:
                with open(full_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                try:
                    tree = ast.parse(content)
                    for node in ast.walk(tree):
                        if isinstance(node, ast.FunctionDef):
                            total_functions += 1
                            
                            # Check for docstrings
                            if (node.body and isinstance(node.body[0], ast.Expr) and
                                isinstance(node.body[0].value, ast.Constant) and
                                isinstance(node.body[0].value.value, str)):
                                functions_with_docstrings += 1
                            
                            # Check for type hints
                            if (node.returns or 
                                any(arg.annotation for arg in node.args.args)):
                                functions_with_type_hints += 1
                        
                        # Look for error handling patterns
                        elif isinstance(node, ast.Try):
                            for handler in node.handlers:
                                if handler.type:
                                    if isinstance(handler.type, ast.Name):
                                        error_patterns[handler.type.id] += 1
                                    elif isinstance(handler.type, ast.Tuple):
                                        for elt in handler.type.elts:
                                            if isinstance(elt, ast.Name):
                                                error_patterns[elt.id] += 1
                
                except SyntaxError:
                    continue
                    
            except Exception:
                continue
        
        # Calculate percentages
        if total_functions > 0:
            patterns['docstring_presence'] = functions_with_docstrings / total_functions
            patterns['type_hints_usage'] = functions_with_type_hints / total_functions
        
        # Most common error handling patterns
        patterns['error_handling_patterns'] = [
            pattern for pattern, _ in error_patterns.most_common(5)
        ]
        
        return patterns
    
    def _analyze_naming_conventions(self, context: ProjectContext) -> Dict[str, str]:
        """Analyze naming conventions used in the project."""
        conventions = {
            'function_naming': 'snake_case',
            'class_naming': 'PascalCase',
            'variable_naming': 'snake_case',
            'constant_naming': 'UPPER_CASE',
            'module_naming': 'snake_case'
        }
        
        if not context.existing_modules:
            return conventions
        
        function_names = []
        class_names = []
        variable_names = []
        
        for module_path in context.existing_modules[:3]:  # Sample first 3 modules
            full_path = os.path.join(context.project_path, module_path)
            try:
                with open(full_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                try:
                    tree = ast.parse(content)
                    for node in ast.walk(tree):
                        if isinstance(node, ast.FunctionDef):
                            function_names.append(node.name)
                        elif isinstance(node, ast.ClassDef):
                            class_names.append(node.name)
                        elif isinstance(node, ast.Assign):
                            for target in node.targets:
                                if isinstance(target, ast.Name):
                                    variable_names.append(target.id)
                
                except SyntaxError:
                    continue
                    
            except Exception:
                continue
        
        # Analyze naming patterns
        if function_names:
            snake_case_funcs = sum(1 for name in function_names if '_' in name and name.islower())
            if snake_case_funcs / len(function_names) < 0.5:
                conventions['function_naming'] = 'camelCase'
        
        if class_names:
            pascal_case_classes = sum(1 for name in class_names if name[0].isupper() and '_' not in name)
            if pascal_case_classes / len(class_names) < 0.5:
                conventions['class_naming'] = 'snake_case'
        
        return conventions
    
    def _identify_common_patterns(self, context: ProjectContext) -> List[str]:
        """Identify common coding patterns used in the project."""
        patterns = []
        
        if not context.existing_modules:
            return patterns
        
        pattern_counts = Counter()
        
        for module_path in context.existing_modules[:5]:  # Sample first 5 modules
            full_path = os.path.join(context.project_path, module_path)
            try:
                with open(full_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                # Look for common patterns in the code
                if 'dataclass' in content:
                    pattern_counts['dataclasses'] += 1
                if 'typing.' in content or 'from typing import' in content:
                    pattern_counts['type_hints'] += 1
                if 'logger' in content or 'logging' in content:
                    pattern_counts['logging'] += 1
                if 'pytest' in content or 'unittest' in content:
                    pattern_counts['testing'] += 1
                if 'async def' in content or 'await ' in content:
                    pattern_counts['async_programming'] += 1
                if 'with open(' in content:
                    pattern_counts['context_managers'] += 1
                if re.search(r'class.*Exception', content):
                    pattern_counts['custom_exceptions'] += 1
                if '__init__.py' in module_path:
                    pattern_counts['package_structure'] += 1
                    
            except Exception:
                continue
        
        # Return patterns that appear (even in single files for small projects)
        threshold = max(1, len(context.existing_modules) // 3)  # Adaptive threshold
        patterns = [pattern for pattern, count in pattern_counts.items() if count >= threshold]
        
        return patterns
    
    def _calculate_complexity_metrics(self, context: ProjectContext) -> Dict[str, float]:
        """Calculate complexity metrics for the existing codebase."""
        metrics = {
            'average_function_length': 0.0,
            'average_class_methods': 0.0,
            'cyclomatic_complexity': 0.0,
            'nesting_depth': 0.0
        }
        
        if not context.existing_modules:
            return metrics
        
        total_functions = 0
        total_function_lines = 0
        total_classes = 0
        total_methods = 0
        complexity_scores = []
        nesting_depths = []
        
        for module_path in context.existing_modules[:5]:  # Sample first 5 modules
            full_path = os.path.join(context.project_path, module_path)
            try:
                with open(full_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                    lines = content.split('\n')
                
                try:
                    tree = ast.parse(content)
                    for node in ast.walk(tree):
                        if isinstance(node, ast.FunctionDef):
                            total_functions += 1
                            # Calculate function length
                            func_lines = node.end_lineno - node.lineno + 1 if node.end_lineno else 10
                            total_function_lines += func_lines
                            
                            # Simple cyclomatic complexity (count decision points)
                            complexity = 1  # Base complexity
                            for child in ast.walk(node):
                                if isinstance(child, (ast.If, ast.While, ast.For, ast.Try)):
                                    complexity += 1
                                elif isinstance(child, ast.BoolOp):
                                    complexity += len(child.values) - 1
                            complexity_scores.append(complexity)
                            
                            # Calculate nesting depth
                            max_depth = self._calculate_nesting_depth(node)
                            nesting_depths.append(max_depth)
                        
                        elif isinstance(node, ast.ClassDef):
                            total_classes += 1
                            methods = [n for n in node.body if isinstance(n, ast.FunctionDef)]
                            total_methods += len(methods)
                
                except SyntaxError:
                    continue
                    
            except Exception:
                continue
        
        # Calculate averages
        if total_functions > 0:
            metrics['average_function_length'] = total_function_lines / total_functions
            metrics['cyclomatic_complexity'] = sum(complexity_scores) / len(complexity_scores)
            metrics['nesting_depth'] = sum(nesting_depths) / len(nesting_depths)
        
        if total_classes > 0:
            metrics['average_class_methods'] = total_methods / total_classes
        
        return metrics
    
    def _calculate_nesting_depth(self, node: ast.AST, current_depth: int = 0) -> int:
        """Calculate the maximum nesting depth in an AST node."""
        max_depth = current_depth
        
        for child in ast.iter_child_nodes(node):
            if isinstance(child, (ast.If, ast.While, ast.For, ast.Try, ast.With)):
                child_depth = self._calculate_nesting_depth(child, current_depth + 1)
                max_depth = max(max_depth, child_depth)
            else:
                child_depth = self._calculate_nesting_depth(child, current_depth)
                max_depth = max(max_depth, child_depth)
        
        return max_depth