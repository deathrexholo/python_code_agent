"""
Standards Manager for applying coding standards and preferences.

This module provides functionality to apply custom coding standards,
format code according to preferences, and ensure Python version compatibility.
"""

import ast
import re
import sys
from typing import Dict, List, Optional, Tuple, Any
from dataclasses import dataclass

from ..models import CodingStandards, OutputPreferences, AgentConfiguration
from ..exceptions import ConfigurationError


@dataclass
class CodeFormatting:
    """Results of code formatting operations."""
    formatted_code: str
    changes_made: List[str]
    warnings: List[str]


class StandardsManager:
    """
    Manages application of coding standards and preferences to generated code.
    
    Provides functionality to format code according to specified standards,
    apply naming conventions, and ensure compatibility with target Python versions.
    """
    
    def __init__(self, configuration: AgentConfiguration):
        """
        Initialize the standards manager.
        
        Args:
            configuration: Agent configuration containing standards and preferences
        """
        self.config = configuration
        self.coding_standards = configuration.coding_standards
        self.output_preferences = configuration.output_preferences
        self._python_features = self._get_python_features(configuration.python_version)
    
    def apply_coding_standards(self, code: str) -> CodeFormatting:
        """
        Apply coding standards to the provided code.
        
        Args:
            code: Python code to format
            
        Returns:
            CodeFormatting: Formatted code with applied standards
            
        Raises:
            ConfigurationError: If code cannot be formatted
        """
        try:
            changes_made = []
            warnings = []
            formatted_code = code
            
            # Apply line length formatting
            if self.coding_standards.max_line_length:
                formatted_code, line_changes = self._apply_line_length(formatted_code)
                changes_made.extend(line_changes)
            
            # Apply indentation standards
            formatted_code, indent_changes = self._apply_indentation(formatted_code)
            changes_made.extend(indent_changes)
            
            # Apply quote style
            if self.coding_standards.quote_style:
                formatted_code, quote_changes = self._apply_quote_style(formatted_code)
                changes_made.extend(quote_changes)
            
            # Apply trailing comma preferences
            if self.coding_standards.trailing_commas:
                formatted_code, comma_changes = self._apply_trailing_commas(formatted_code)
                changes_made.extend(comma_changes)
            
            # Apply blank line standards
            formatted_code, blank_changes = self._apply_blank_lines(formatted_code)
            changes_made.extend(blank_changes)
            
            # Apply naming conventions
            formatted_code, naming_changes, naming_warnings = self._apply_naming_conventions(formatted_code)
            changes_made.extend(naming_changes)
            warnings.extend(naming_warnings)
            
            # Apply import organization
            if self.output_preferences.organize_imports:
                formatted_code, import_changes = self._organize_imports(formatted_code)
                changes_made.extend(import_changes)
            
            return CodeFormatting(
                formatted_code=formatted_code,
                changes_made=changes_made,
                warnings=warnings
            )
            
        except Exception as e:
            raise ConfigurationError(f"Failed to apply coding standards: {e}")
    
    def apply_output_preferences(self, code: str, code_type: str = "module") -> str:
        """
        Apply output preferences to generated code.
        
        Args:
            code: Generated code to format
            code_type: Type of code (function, class, module, etc.)
            
        Returns:
            str: Code formatted according to output preferences
        """
        formatted_code = code
        
        # Add file header if specified
        if self.output_preferences.file_header_template and code_type == "module":
            header = self._format_file_header()
            formatted_code = f"{header}\n\n{formatted_code}"
        
        # Add or remove type hints based on preferences
        if not self.output_preferences.include_type_hints:
            formatted_code = self._remove_type_hints(formatted_code)
        
        # Add or remove docstrings based on preferences
        if not self.output_preferences.include_docstrings:
            formatted_code = self._remove_docstrings(formatted_code)
        
        # Add or remove comments based on preferences
        if not self.output_preferences.include_comments:
            formatted_code = self._remove_comments(formatted_code)
        
        return formatted_code
    
    def check_python_version_compatibility(self, code: str) -> Tuple[bool, List[str]]:
        """
        Check if code is compatible with the target Python version.
        
        Args:
            code: Python code to check
            
        Returns:
            Tuple[bool, List[str]]: (is_compatible, list_of_issues)
        """
        issues = []
        
        try:
            # Parse the code to check for syntax compatibility
            tree = ast.parse(code)
            
            # Check for features not available in target version
            for node in ast.walk(tree):
                issue = self._check_node_compatibility(node)
                if issue:
                    issues.append(issue)
            
            # Check for specific syntax patterns
            syntax_issues = self._check_syntax_patterns(code)
            issues.extend(syntax_issues)
            
            return len(issues) == 0, issues
            
        except SyntaxError as e:
            issues.append(f"Syntax error: {e}")
            return False, issues
    
    def get_naming_convention_for_type(self, identifier_type: str) -> str:
        """
        Get the naming convention for a specific identifier type.
        
        Args:
            identifier_type: Type of identifier (function, class, variable, etc.)
            
        Returns:
            str: Naming convention (snake_case, PascalCase, etc.)
        """
        return self.coding_standards.naming_convention.get(
            identifier_type, "snake_case"
        )
    
    def validate_identifier_name(self, name: str, identifier_type: str) -> Tuple[bool, Optional[str]]:
        """
        Validate an identifier name against naming conventions.
        
        Args:
            name: Identifier name to validate
            identifier_type: Type of identifier
            
        Returns:
            Tuple[bool, Optional[str]]: (is_valid, suggested_name)
        """
        convention = self.get_naming_convention_for_type(identifier_type)
        
        if convention == "snake_case":
            is_valid = re.match(r'^[a-z_][a-z0-9_]*$', name) is not None
            suggested = self._to_snake_case(name) if not is_valid else None
        elif convention == "PascalCase":
            is_valid = re.match(r'^[A-Z][a-zA-Z0-9]*$', name) is not None
            suggested = self._to_pascal_case(name) if not is_valid else None
        elif convention == "UPPER_CASE":
            is_valid = re.match(r'^[A-Z_][A-Z0-9_]*$', name) is not None
            suggested = self._to_upper_case(name) if not is_valid else None
        else:
            is_valid = True
            suggested = None
        
        return is_valid, suggested
    
    def _apply_line_length(self, code: str) -> Tuple[str, List[str]]:
        """Apply line length formatting."""
        lines = code.split('\n')
        changes = []
        max_length = self.coding_standards.max_line_length
        
        formatted_lines = []
        for i, line in enumerate(lines):
            if len(line) > max_length:
                # Simple line breaking for long lines
                if ',' in line and not line.strip().startswith('#'):
                    # Break on commas for function calls, lists, etc.
                    formatted_line = self._break_long_line(line, max_length)
                    formatted_lines.append(formatted_line)
                    changes.append(f"Line {i+1}: Broke long line at {len(line)} characters")
                else:
                    formatted_lines.append(line)
            else:
                formatted_lines.append(line)
        
        return '\n'.join(formatted_lines), changes
    
    def _apply_indentation(self, code: str) -> Tuple[str, List[str]]:
        """Apply indentation standards."""
        lines = code.split('\n')
        changes = []
        indent_char = '\t' if self.coding_standards.use_tabs else ' '
        indent_size = 1 if self.coding_standards.use_tabs else self.coding_standards.indent_size
        
        formatted_lines = []
        for i, line in enumerate(lines):
            if line.strip():  # Skip empty lines
                # Count current indentation
                current_indent = len(line) - len(line.lstrip())
                if current_indent > 0:
                    # Calculate proper indentation level
                    indent_level = current_indent // 4  # Assume 4-space indents in original
                    new_indent = indent_char * (indent_level * indent_size)
                    new_line = new_indent + line.lstrip()
                    
                    if new_line != line:
                        changes.append(f"Line {i+1}: Fixed indentation")
                    
                    formatted_lines.append(new_line)
                else:
                    formatted_lines.append(line)
            else:
                formatted_lines.append(line)
        
        return '\n'.join(formatted_lines), changes
    
    def _apply_quote_style(self, code: str) -> Tuple[str, List[str]]:
        """Apply quote style preferences."""
        changes = []
        
        if self.coding_standards.quote_style == "single":
            # Convert double quotes to single quotes (simple implementation)
            pattern = r'"([^"\\]*(\\.[^"\\]*)*)"'
            matches = list(re.finditer(pattern, code))
            
            if matches:
                changes.append(f"Converted {len(matches)} double quotes to single quotes")
                code = re.sub(pattern, r"'\1'", code)
        
        elif self.coding_standards.quote_style == "double":
            # Convert single quotes to double quotes
            pattern = r"'([^'\\]*(\\.[^'\\]*)*)'"
            matches = list(re.finditer(pattern, code))
            
            if matches:
                changes.append(f"Converted {len(matches)} single quotes to double quotes")
                code = re.sub(pattern, r'"\1"', code)
        
        return code, changes
    
    def _apply_trailing_commas(self, code: str) -> Tuple[str, List[str]]:
        """Apply trailing comma preferences."""
        changes = []
        
        if self.coding_standards.trailing_commas:
            # Add trailing commas to multi-line structures (simplified)
            lines = code.split('\n')
            formatted_lines = []
            
            for i, line in enumerate(lines):
                stripped = line.strip()
                if (stripped.endswith(']') or stripped.endswith('}') or stripped.endswith(')')):
                    # Check if previous line should have trailing comma
                    if i > 0:
                        prev_line = lines[i-1].strip()
                        if (prev_line and not prev_line.endswith(',') and 
                            not prev_line.endswith('(') and not prev_line.endswith('[') and 
                            not prev_line.endswith('{')):
                            lines[i-1] = lines[i-1].rstrip() + ','
                            changes.append(f"Line {i}: Added trailing comma")
                
                formatted_lines.append(line)
            
            code = '\n'.join(lines)
        
        return code, changes
    
    def _apply_blank_lines(self, code: str) -> Tuple[str, List[str]]:
        """Apply blank line standards."""
        lines = code.split('\n')
        changes = []
        formatted_lines = []
        
        i = 0
        while i < len(lines):
            line = lines[i]
            
            # Handle imports
            if line.startswith('import ') or line.startswith('from '):
                formatted_lines.append(line)
                # Look for end of import block
                j = i + 1
                while j < len(lines) and (lines[j].startswith('import ') or 
                                         lines[j].startswith('from ') or 
                                         lines[j].strip() == ''):
                    if lines[j].strip():  # Non-empty import line
                        formatted_lines.append(lines[j])
                    j += 1
                
                # Add required blank lines after imports
                blank_lines_needed = self.coding_standards.blank_lines_after_imports
                blank_lines_added = 0
                while blank_lines_added < blank_lines_needed:
                    formatted_lines.append('')
                    blank_lines_added += 1
                
                if blank_lines_added > 0:
                    changes.append(f"Added {blank_lines_added} blank lines after imports")
                
                i = j
                continue
            
            # Handle class definitions
            elif line.startswith('class '):
                # Add blank lines before class
                if formatted_lines and formatted_lines[-1].strip():
                    blank_lines_needed = self.coding_standards.blank_lines_after_class
                    for _ in range(blank_lines_needed):
                        formatted_lines.append('')
                    changes.append(f"Added blank lines before class definition")
                
                formatted_lines.append(line)
            
            # Handle function definitions
            elif line.startswith('def '):
                # Add blank lines before function (if not inside class)
                if formatted_lines and formatted_lines[-1].strip() and not any(
                    l.strip().startswith('class ') for l in formatted_lines[-5:]
                ):
                    blank_lines_needed = self.coding_standards.blank_lines_after_function
                    for _ in range(blank_lines_needed):
                        formatted_lines.append('')
                    changes.append(f"Added blank lines before function definition")
                
                formatted_lines.append(line)
            
            else:
                formatted_lines.append(line)
            
            i += 1
        
        return '\n'.join(formatted_lines), changes
    
    def _apply_naming_conventions(self, code: str) -> Tuple[str, List[str], List[str]]:
        """Apply naming convention standards."""
        changes = []
        warnings = []
        
        try:
            tree = ast.parse(code)
            
            # Collect identifiers that need renaming
            renames = {}
            
            for node in ast.walk(tree):
                if isinstance(node, ast.FunctionDef):
                    is_valid, suggested = self.validate_identifier_name(node.name, 'function')
                    if not is_valid and suggested:
                        renames[node.name] = suggested
                        changes.append(f"Renamed function '{node.name}' to '{suggested}'")
                
                elif isinstance(node, ast.ClassDef):
                    is_valid, suggested = self.validate_identifier_name(node.name, 'class')
                    if not is_valid and suggested:
                        renames[node.name] = suggested
                        changes.append(f"Renamed class '{node.name}' to '{suggested}'")
            
            # Apply renames to code
            for old_name, new_name in renames.items():
                # Simple regex replacement (could be improved with AST transformation)
                pattern = r'\b' + re.escape(old_name) + r'\b'
                code = re.sub(pattern, new_name, code)
            
        except SyntaxError:
            warnings.append("Could not parse code for naming convention analysis")
        
        return code, changes, warnings
    
    def _organize_imports(self, code: str) -> Tuple[str, List[str]]:
        """Organize and sort imports."""
        lines = code.split('\n')
        changes = []
        
        # Find import lines
        import_lines = []
        other_lines = []
        in_imports = True
        
        for line in lines:
            if line.startswith('import ') or line.startswith('from '):
                if in_imports:
                    import_lines.append(line)
                else:
                    other_lines.append(line)
            elif line.strip() == '':
                if in_imports and import_lines:
                    import_lines.append(line)
                else:
                    other_lines.append(line)
            else:
                in_imports = False
                other_lines.append(line)
        
        # Sort imports if requested
        if self.output_preferences.sort_imports and import_lines:
            # Separate standard library, third-party, and local imports
            stdlib_imports = []
            third_party_imports = []
            local_imports = []
            
            for imp in import_lines:
                if imp.strip():
                    if self._is_stdlib_import(imp):
                        stdlib_imports.append(imp)
                    elif imp.startswith('from .') or imp.startswith('from ..'):
                        local_imports.append(imp)
                    else:
                        third_party_imports.append(imp)
            
            # Sort each group
            stdlib_imports.sort()
            third_party_imports.sort()
            local_imports.sort()
            
            # Combine with blank lines between groups
            organized_imports = []
            if stdlib_imports:
                organized_imports.extend(stdlib_imports)
                if third_party_imports or local_imports:
                    organized_imports.append('')
            
            if third_party_imports:
                organized_imports.extend(third_party_imports)
                if local_imports:
                    organized_imports.append('')
            
            if local_imports:
                organized_imports.extend(local_imports)
            
            if organized_imports != import_lines:
                changes.append("Organized and sorted imports")
                import_lines = organized_imports
        
        # Reconstruct code
        if import_lines:
            result_lines = import_lines + [''] + other_lines
        else:
            result_lines = other_lines
        
        return '\n'.join(result_lines), changes
    
    def _break_long_line(self, line: str, max_length: int) -> str:
        """Break a long line at appropriate points."""
        if len(line) <= max_length:
            return line
        
        # Simple line breaking at commas
        if ',' in line:
            parts = line.split(',')
            result_lines = []
            current_line = parts[0]
            indent = len(line) - len(line.lstrip())
            
            for part in parts[1:]:
                test_line = current_line + ',' + part
                if len(test_line) <= max_length:
                    current_line = test_line
                else:
                    result_lines.append(current_line + ',')
                    current_line = ' ' * (indent + 4) + part.lstrip()
            
            result_lines.append(current_line)
            return '\n'.join(result_lines)
        
        return line
    
    def _format_file_header(self) -> str:
        """Format file header template."""
        if not self.output_preferences.file_header_template:
            return ""
        
        # Simple template substitution
        header = self.output_preferences.file_header_template
        # Could add more sophisticated template variables here
        return header
    
    def _remove_type_hints(self, code: str) -> str:
        """Remove type hints from code."""
        # Simple regex-based removal (could be improved with AST)
        code = re.sub(r':\s*[A-Za-z_][A-Za-z0-9_\[\],\s]*(?=\s*[=)])', '', code)
        code = re.sub(r'->\s*[A-Za-z_][A-Za-z0-9_\[\],\s]*:', ':', code)
        return code
    
    def _remove_docstrings(self, code: str) -> str:
        """Remove docstrings from code."""
        # Remove triple-quoted strings that are likely docstrings
        code = re.sub(r'^\s*""".*?"""\s*$', '', code, flags=re.MULTILINE | re.DOTALL)
        code = re.sub(r"^\s*'''.*?'''\s*$", '', code, flags=re.MULTILINE | re.DOTALL)
        return code
    
    def _remove_comments(self, code: str) -> str:
        """Remove comments from code."""
        lines = code.split('\n')
        result_lines = []
        
        for line in lines:
            # Remove inline comments but preserve strings
            in_string = False
            quote_char = None
            result_line = ""
            
            i = 0
            while i < len(line):
                char = line[i]
                
                if not in_string and char in ['"', "'"]:
                    in_string = True
                    quote_char = char
                    result_line += char
                elif in_string and char == quote_char:
                    in_string = False
                    quote_char = None
                    result_line += char
                elif not in_string and char == '#':
                    break  # Rest of line is comment
                else:
                    result_line += char
                
                i += 1
            
            result_lines.append(result_line.rstrip())
        
        return '\n'.join(result_lines)
    
    def _check_node_compatibility(self, node: ast.AST) -> Optional[str]:
        """Check if an AST node is compatible with target Python version."""
        version_tuple = tuple(map(int, self.config.python_version.split('.')[:2]))
        
        # Check for features introduced in newer versions
        if isinstance(node, ast.NamedExpr) and version_tuple < (3, 8):
            return "Walrus operator (:=) requires Python 3.8+"
        
        if isinstance(node, ast.Match) and version_tuple < (3, 10):
            return "Match statement requires Python 3.10+"
        
        # Add more version checks as needed
        return None
    
    def _check_syntax_patterns(self, code: str) -> List[str]:
        """Check for syntax patterns that may not be compatible."""
        issues = []
        version_tuple = tuple(map(int, self.config.python_version.split('.')[:2]))
        
        # Check for f-strings
        if version_tuple < (3, 6) and re.search(r'f["\']', code):
            issues.append("f-strings require Python 3.6+")
        
        # Check for type hints
        if version_tuple < (3, 5) and re.search(r':\s*[A-Za-z_]', code):
            issues.append("Type hints require Python 3.5+")
        
        return issues
    
    def _is_stdlib_import(self, import_line: str) -> bool:
        """Check if an import is from the standard library."""
        stdlib_modules = {
            'os', 'sys', 'json', 'yaml', 're', 'ast', 'pathlib', 'typing',
            'dataclasses', 'enum', 'collections', 'itertools', 'functools',
            'unittest', 'tempfile', 'shutil', 'datetime', 'time', 'math',
            'random', 'string', 'io', 'csv', 'sqlite3', 'urllib', 'http'
        }
        
        # Extract module name from import statement
        if import_line.startswith('import '):
            module = import_line[7:].split('.')[0].split(' as ')[0].strip()
        elif import_line.startswith('from '):
            module = import_line[5:].split('.')[0].split(' import ')[0].strip()
        else:
            return False
        
        return module in stdlib_modules
    
    def _to_snake_case(self, name: str) -> str:
        """Convert name to snake_case."""
        # Insert underscores before uppercase letters
        s1 = re.sub('(.)([A-Z][a-z]+)', r'\1_\2', name)
        return re.sub('([a-z0-9])([A-Z])', r'\1_\2', s1).lower()
    
    def _to_pascal_case(self, name: str) -> str:
        """Convert name to PascalCase."""
        return ''.join(word.capitalize() for word in name.split('_'))
    
    def _to_upper_case(self, name: str) -> str:
        """Convert name to UPPER_CASE."""
        return self._to_snake_case(name).upper()
    
    def _get_python_features(self, version: str) -> Dict[str, bool]:
        """Get available Python features for the target version."""
        version_tuple = tuple(map(int, version.split('.')[:2]))
        
        return {
            'f_strings': version_tuple >= (3, 6),
            'type_hints': version_tuple >= (3, 5),
            'walrus_operator': version_tuple >= (3, 8),
            'match_statement': version_tuple >= (3, 10),
            'union_types': version_tuple >= (3, 10),
        }