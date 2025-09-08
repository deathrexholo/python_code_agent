"""
Dependency resolution system for analyzing and managing code dependencies.

This module provides functionality for analyzing import statements,
detecting dependency conflicts, and identifying standard library vs external packages.
"""

from typing import List, Dict, Set, Optional, Tuple
import ast
import sys
import importlib.util
from ..models import Dependency, CodeStructure, Import
from ..exceptions import AgentError


class DependencyResolver:
    """
    Resolver for analyzing and managing code dependencies.
    
    This class handles import statement analysis, dependency conflict detection,
    and standard library identification.
    """
    
    def __init__(self):
        """Initialize the dependency resolver."""
        # Standard library modules (Python 3.8+)
        self._standard_library = {
            # Built-in modules
            'sys', 'os', 'io', 'time', 'datetime', 'math', 'random', 'json',
            'csv', 're', 'collections', 'itertools', 'functools', 'operator',
            'pathlib', 'glob', 'shutil', 'tempfile', 'subprocess', 'threading',
            'multiprocessing', 'asyncio', 'concurrent', 'queue', 'socket',
            'urllib', 'http', 'email', 'html', 'xml', 'sqlite3', 'pickle',
            'base64', 'hashlib', 'hmac', 'secrets', 'uuid', 'logging',
            'argparse', 'configparser', 'unittest', 'doctest', 'pdb',
            'profile', 'cProfile', 'timeit', 'trace', 'gc', 'weakref',
            'copy', 'pprint', 'reprlib', 'enum', 'types', 'typing',
            'dataclasses', 'contextlib', 'abc', 'atexit', 'traceback',
            'warnings', 'inspect', 'dis', 'importlib', 'pkgutil', 'modulefinder'
        }
        
        # Common external packages
        self._common_external = {
            'numpy', 'pandas', 'matplotlib', 'seaborn', 'scipy', 'sklearn',
            'requests', 'flask', 'django', 'fastapi', 'sqlalchemy', 'pymongo',
            'redis', 'celery', 'pytest', 'click', 'pydantic', 'jinja2',
            'pillow', 'opencv', 'tensorflow', 'torch', 'keras', 'plotly'
        }
        
        # Dependency conflicts (packages that shouldn't be used together)
        self._conflicts = {
            ('tensorflow', 'torch'): "TensorFlow and PyTorch may conflict",
            ('flask', 'django'): "Flask and Django are alternative frameworks",
            ('requests', 'urllib3'): "Requests includes urllib3, avoid direct urllib3 usage"
        }
    
    def analyze_imports(self, code: str) -> List[Import]:
        """
        Analyze import statements in code and return Import objects.
        
        Args:
            code: Python source code to analyze
            
        Returns:
            List[Import]: List of import statements found
            
        Raises:
            AgentError: If code parsing fails
        """
        try:
            tree = ast.parse(code)
            imports = []
            
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    for alias in node.names:
                        import_obj = Import(
                            module=alias.name,
                            alias=alias.asname,
                            is_from_import=False
                        )
                        imports.append(import_obj)
                
                elif isinstance(node, ast.ImportFrom):
                    if node.module:
                        items = [alias.name for alias in node.names]
                        import_obj = Import(
                            module=node.module,
                            items=items,
                            is_from_import=True
                        )
                        imports.append(import_obj)
            
            return imports
            
        except SyntaxError as e:
            raise AgentError(f"Failed to parse code for import analysis: {str(e)}")
    
    def identify_dependencies(self, imports: List[Import]) -> List[Dependency]:
        """
        Convert Import objects to Dependency objects with metadata.
        
        Args:
            imports: List of Import objects
            
        Returns:
            List[Dependency]: Dependencies with standard library identification
        """
        dependencies = []
        seen_modules = set()
        
        for import_obj in imports:
            # Get the root module name
            root_module = import_obj.module.split('.')[0]
            
            if root_module not in seen_modules:
                seen_modules.add(root_module)
                
                dependency = Dependency(
                    name=root_module,
                    is_standard_library=self._is_standard_library(root_module),
                    import_path=import_obj.module
                )
                dependencies.append(dependency)
        
        return dependencies    

    def detect_conflicts(self, dependencies: List[Dependency]) -> List[str]:
        """
        Detect potential conflicts between dependencies.
        
        Args:
            dependencies: List of dependencies to check
            
        Returns:
            List[str]: List of conflict warnings
        """
        conflicts = []
        dep_names = {dep.name for dep in dependencies}
        
        # Check for known conflicts
        for (pkg1, pkg2), message in self._conflicts.items():
            if pkg1 in dep_names and pkg2 in dep_names:
                conflicts.append(f"Conflict detected: {message}")
        
        # Check for version conflicts (simplified)
        name_counts = {}
        for dep in dependencies:
            if dep.name in name_counts:
                name_counts[dep.name] += 1
            else:
                name_counts[dep.name] = 1
        
        for name, count in name_counts.items():
            if count > 1:
                conflicts.append(f"Multiple imports of {name} detected")
        
        return conflicts
    
    def generate_import_statements(self, dependencies: List[Dependency]) -> List[str]:
        """
        Generate import statements for dependencies.
        
        Args:
            dependencies: List of dependencies
            
        Returns:
            List[str]: Import statements as strings
        """
        import_statements = []
        
        # Sort dependencies: standard library first, then external
        std_deps = [dep for dep in dependencies if dep.is_standard_library]
        ext_deps = [dep for dep in dependencies if not dep.is_standard_library]
        
        # Generate standard library imports
        for dep in sorted(std_deps, key=lambda x: x.name):
            import_statements.append(f"import {dep.name}")
        
        # Add blank line if both types exist
        if std_deps and ext_deps:
            import_statements.append("")
        
        # Generate external library imports
        for dep in sorted(ext_deps, key=lambda x: x.name):
            import_statements.append(f"import {dep.name}")
        
        return import_statements
    
    def resolve_dependencies(self, structure: CodeStructure) -> List[Dependency]:
        """
        Resolve all dependencies for a code structure.
        
        Args:
            structure: Code structure to analyze
            
        Returns:
            List[Dependency]: Resolved dependencies
        """
        all_dependencies = []
        
        # Add existing dependencies
        if structure.dependencies:
            all_dependencies.extend(structure.dependencies)
        
        # Analyze module imports
        for module_spec in structure.modules:
            for import_obj in module_spec.imports:
                root_module = import_obj.module.split('.')[0]
                
                # Check if already in dependencies
                if not any(dep.name == root_module for dep in all_dependencies):
                    dependency = Dependency(
                        name=root_module,
                        is_standard_library=self._is_standard_library(root_module),
                        import_path=import_obj.module
                    )
                    all_dependencies.append(dependency)
        
        # Add inferred dependencies based on function/class names
        inferred_deps = self._infer_dependencies_from_structure(structure)
        for dep in inferred_deps:
            if not any(existing.name == dep.name for existing in all_dependencies):
                all_dependencies.append(dep)
        
        return all_dependencies
    
    def _is_standard_library(self, module_name: str) -> bool:
        """Check if a module is part of the standard library."""
        # Check our known standard library set
        if module_name in self._standard_library:
            return True
        
        # Try to find the module spec
        try:
            spec = importlib.util.find_spec(module_name)
            if spec is None:
                return False
            
            # Check if it's in the standard library path
            if spec.origin:
                stdlib_path = sys.stdlib_module_names if hasattr(sys, 'stdlib_module_names') else set()
                return module_name in stdlib_path or 'site-packages' not in spec.origin
            
        except (ImportError, ValueError, ModuleNotFoundError):
            pass
        
        return False
    
    def _infer_dependencies_from_structure(self, structure: CodeStructure) -> List[Dependency]:
        """Infer dependencies from function and class names."""
        inferred = []
        
        # Check function names for common patterns
        all_functions = structure.functions[:]
        for module_spec in structure.modules:
            all_functions.extend(module_spec.functions)
        for class_spec in structure.classes:
            all_functions.extend(class_spec.methods)
        
        for func_spec in all_functions:
            func_name = func_spec.name.lower()
            
            # HTTP/API related
            if any(keyword in func_name for keyword in ['request', 'http', 'api', 'fetch']):
                if not any(dep.name == 'requests' for dep in inferred):
                    inferred.append(Dependency(name='requests', is_standard_library=False))
            
            # JSON processing
            if any(keyword in func_name for keyword in ['json', 'parse_json', 'to_json']):
                if not any(dep.name == 'json' for dep in inferred):
                    inferred.append(Dependency(name='json', is_standard_library=True))
            
            # Date/time processing
            if any(keyword in func_name for keyword in ['date', 'time', 'timestamp']):
                if not any(dep.name == 'datetime' for dep in inferred):
                    inferred.append(Dependency(name='datetime', is_standard_library=True))
            
            # File operations
            if any(keyword in func_name for keyword in ['file', 'read', 'write', 'path']):
                if not any(dep.name == 'pathlib' for dep in inferred):
                    inferred.append(Dependency(name='pathlib', is_standard_library=True))
            
            # Regular expressions
            if any(keyword in func_name for keyword in ['regex', 'pattern', 'match']):
                if not any(dep.name == 're' for dep in inferred):
                    inferred.append(Dependency(name='re', is_standard_library=True))
        
        return inferred