"""
Code generator for creating Python code from specifications.

This module contains the CodeGenerator class that transforms structured
specifications into syntactically correct Python code using templates.
"""

import re
import textwrap
from typing import Dict, Any, Optional, List
from string import Template

from ..models import FunctionSpec, ClassSpec, ModuleSpec, ApplicationSpec, Parameter, Attribute, Import, Constant
from ..exceptions import CodeGenerationError


class CodeTemplate:
    """Manages code templates for different Python constructs."""
    
    def __init__(self, template_string: str, required_vars: Optional[List[str]] = None):
        """
        Initialize a code template.
        
        Args:
            template_string: Template string with placeholders
            required_vars: List of required template variables
        """
        self.template = Template(template_string)
        self.required_vars = required_vars or []
    
    def render(self, **kwargs) -> str:
        """
        Render the template with provided variables.
        
        Args:
            **kwargs: Template variables
            
        Returns:
            str: Rendered template
            
        Raises:
            CodeGenerationError: If required variables are missing
        """
        try:
            # Check for required variables
            missing_vars = [var for var in self.required_vars if var not in kwargs]
            if missing_vars:
                raise CodeGenerationError(
                    f"Missing required template variables: {missing_vars}",
                    generation_stage="template_rendering"
                )
            
            return self.template.safe_substitute(**kwargs)
        except Exception as e:
            raise CodeGenerationError(
                f"Template rendering failed: {str(e)}",
                generation_stage="template_rendering"
            )


class TemplateManager:
    """Manages a collection of code templates."""
    
    def __init__(self):
        """Initialize the template manager with default templates."""
        self._templates: Dict[str, CodeTemplate] = {}
        self._load_default_templates()
    
    def _load_default_templates(self):
        """Load default Python code templates."""
        # Function template
        function_template = '''def ${name}(${parameters})${return_annotation}:
    """${docstring}"""
    ${body}'''
        
        # Class template
        class_template = '''class ${name}${inheritance}:
    """${docstring}"""
${body}'''
        
        # Module template
        module_template = '''"""${docstring}"""
${imports}

${constants}

${code}'''
        
        # Method template
        method_template = '''${indent}def ${name}(${parameters})${return_annotation}:
${indent}    """${docstring}"""
${indent}    ${body}'''
        
        self._templates = {
            'function': CodeTemplate(function_template, ['name', 'parameters', 'docstring', 'body']),
            'class': CodeTemplate(class_template, ['name', 'docstring', 'body']),
            'module': CodeTemplate(module_template, ['docstring']),
            'method': CodeTemplate(method_template, ['name', 'parameters', 'docstring', 'body', 'indent'])
        }
    
    def get_template(self, template_name: str) -> CodeTemplate:
        """
        Get a template by name.
        
        Args:
            template_name: Name of the template
            
        Returns:
            CodeTemplate: The requested template
            
        Raises:
            CodeGenerationError: If template not found
        """
        if template_name not in self._templates:
            raise CodeGenerationError(
                f"Template '{template_name}' not found",
                generation_stage="template_lookup"
            )
        return self._templates[template_name]
    
    def add_template(self, name: str, template: CodeTemplate):
        """
        Add a custom template.
        
        Args:
            name: Template name
            template: CodeTemplate instance
        """
        self._templates[name] = template
    
    def list_templates(self) -> List[str]:
        """
        List all available template names.
        
        Returns:
            List[str]: Template names
        """
        return list(self._templates.keys())


class CodeFormatter:
    """Utilities for formatting Python code."""
    
    @staticmethod
    def format_parameters(parameters: List[Parameter]) -> str:
        """
        Format function parameters into a parameter string.
        
        Args:
            parameters: List of Parameter objects
            
        Returns:
            str: Formatted parameter string
        """
        if not parameters:
            return ""
        
        param_strings = []
        for param in parameters:
            param_str = param.name
            
            # Add type annotation if available
            if param.param_type:
                type_name = getattr(param.param_type, '__name__', str(param.param_type))
                param_str += f": {type_name}"
            
            # Add default value if available
            if param.default_value is not None:
                if isinstance(param.default_value, str):
                    param_str += f' = "{param.default_value}"'
                else:
                    param_str += f" = {param.default_value}"
            
            param_strings.append(param_str)
        
        return ", ".join(param_strings)
    
    @staticmethod
    def format_return_annotation(return_type: Optional[Any]) -> str:
        """
        Format return type annotation.
        
        Args:
            return_type: Return type
            
        Returns:
            str: Formatted return annotation
        """
        if return_type is None:
            return ""
        
        type_name = getattr(return_type, '__name__', str(return_type))
        return f" -> {type_name}"
    
    @staticmethod
    def format_inheritance(base_classes: List[str]) -> str:
        """
        Format class inheritance.
        
        Args:
            base_classes: List of base class names
            
        Returns:
            str: Formatted inheritance string
        """
        if not base_classes:
            return ""
        return f"({', '.join(base_classes)})"
    
    @staticmethod
    def format_imports(imports: List[Import]) -> str:
        """
        Format import statements.
        
        Args:
            imports: List of Import objects
            
        Returns:
            str: Formatted import statements
        """
        if not imports:
            return ""
        
        import_lines = []
        for imp in imports:
            if imp.is_from_import:
                items_str = ", ".join(imp.items) if imp.items else "*"
                line = f"from {imp.module} import {items_str}"
                if imp.alias:
                    line += f" as {imp.alias}"
            else:
                line = f"import {imp.module}"
                if imp.alias:
                    line += f" as {imp.alias}"
            import_lines.append(line)
        
        return "\n".join(import_lines)
    
    @staticmethod
    def format_docstring(docstring: str, indent_level: int = 0) -> str:
        """
        Format a docstring with proper indentation.
        
        Args:
            docstring: Raw docstring text
            indent_level: Indentation level (number of spaces)
            
        Returns:
            str: Formatted docstring
        """
        if not docstring.strip():
            return "TODO: Add docstring"
        
        # Clean and wrap the docstring
        cleaned = textwrap.dedent(docstring).strip()
        if indent_level > 0:
            indent = " " * indent_level
            lines = cleaned.split('\n')
            indented_lines = [indent + line if line.strip() else line for line in lines]
            return '\n'.join(indented_lines)
        
        return cleaned
    
    @staticmethod
    def indent_code(code: str, indent_level: int) -> str:
        """
        Indent code by the specified number of spaces.
        
        Args:
            code: Code to indent
            indent_level: Number of spaces to indent
            
        Returns:
            str: Indented code
        """
        if indent_level <= 0:
            return code
        
        indent = " " * indent_level
        lines = code.split('\n')
        indented_lines = [indent + line if line.strip() else line for line in lines]
        return '\n'.join(indented_lines)
    
    @staticmethod
    def clean_code(code: str) -> str:
        """
        Clean up generated code by removing extra whitespace and formatting.
        
        Args:
            code: Raw generated code
            
        Returns:
            str: Cleaned code
        """
        # Remove excessive blank lines
        code = re.sub(r'\n\s*\n\s*\n', '\n\n', code)
        
        # Remove trailing whitespace
        lines = [line.rstrip() for line in code.split('\n')]
        
        # Remove leading/trailing empty lines
        while lines and not lines[0].strip():
            lines.pop(0)
        while lines and not lines[-1].strip():
            lines.pop()
        
        return '\n'.join(lines)


class CodeGenerator:
    """
    Generator for creating Python code from structured specifications.
    
    This class uses templates and formatting utilities to generate
    syntactically correct Python code from specifications.
    """
    
    def __init__(self, template_manager: Optional[TemplateManager] = None):
        """
        Initialize the code generator.
        
        Args:
            template_manager: Optional custom template manager
        """
        self.template_manager = template_manager or TemplateManager()
        self.formatter = CodeFormatter()
    
    def generate_function(self, spec: FunctionSpec) -> str:
        """
        Generate Python function code from specification.
        
        Args:
            spec: Function specification
            
        Returns:
            str: Generated function code
            
        Raises:
            CodeGenerationError: If generation fails
        """
        try:
            # Validate the specification
            if not spec.name or not spec.name.strip():
                raise CodeGenerationError(
                    "Function name is required",
                    generation_stage="function_validation",
                    specification={"name": spec.name}
                )
            
            # Format function components
            parameters = self.formatter.format_parameters(spec.parameters)
            return_annotation = self.formatter.format_return_annotation(spec.return_type)
            docstring = self.formatter.format_docstring(spec.docstring)
            
            # Generate function body
            if spec.implementation_notes:
                body_comments = [f"# {note}" for note in spec.implementation_notes]
                # Format with proper indentation
                body = body_comments[0] if body_comments else ""
                for comment in body_comments[1:]:
                    body += f"\n        {comment}"
                body += "\n        pass"
            else:
                body = "# TODO: Implement this function\n    pass"
            
            # Add decorators if specified
            decorators = ""
            if spec.decorators:
                decorator_lines = [f"@{decorator}" for decorator in spec.decorators]
                decorators = "\n".join(decorator_lines) + "\n"
            
            # Handle async functions
            func_keyword = "async def" if spec.is_async else "def"
            
            # Get the function template
            template = self.template_manager.get_template('function')
            
            # Render the function
            function_code = template.render(
                name=spec.name,
                parameters=parameters,
                return_annotation=return_annotation,
                docstring=docstring,
                body=body
            )
            
            # Add decorators if present
            if decorators:
                function_code = decorators + function_code
            
            # Handle async functions by replacing "def" with "async def"
            if spec.is_async:
                function_code = function_code.replace("def " + spec.name, "async def " + spec.name, 1)
            
            # Clean and return the generated code
            return self.formatter.clean_code(function_code)
            
        except CodeGenerationError:
            raise
        except Exception as e:
            raise CodeGenerationError(
                f"Function generation failed: {str(e)}",
                generation_stage="function_generation",
                specification={"name": spec.name, "parameters": len(spec.parameters)}
            )
    
    def generate_class(self, spec: ClassSpec) -> str:
        """
        Generate Python class code from specification.
        
        Args:
            spec: Class specification
            
        Returns:
            str: Generated class code
            
        Raises:
            CodeGenerationError: If generation fails
        """
        try:
            # Validate the specification
            if not spec.name or not spec.name.strip():
                raise CodeGenerationError(
                    "Class name is required",
                    generation_stage="class_validation",
                    specification={"name": spec.name}
                )
            
            # Format class components
            inheritance = self.formatter.format_inheritance(spec.base_classes)
            docstring = self.formatter.format_docstring(spec.docstring)
            
            # Generate class body
            body_parts = []
            
            # Add attributes if any
            if spec.attributes:
                body_parts.append(self._generate_class_attributes(spec.attributes))
            
            # Generate __init__ method if attributes exist
            if spec.attributes:
                init_method = self._generate_init_method(spec.attributes)
                body_parts.append(init_method)
            
            # Add methods
            if spec.methods:
                for method in spec.methods:
                    method_code = self._generate_class_method(method)
                    body_parts.append(method_code)
            
            # If no body parts, add a pass statement
            if not body_parts:
                body_parts.append("    pass")
            
            # Join all body parts
            body = "\n\n".join(body_parts)
            
            # Add decorators if specified
            decorators = ""
            if spec.decorators:
                decorator_lines = [f"@{decorator}" for decorator in spec.decorators]
                decorators = "\n".join(decorator_lines) + "\n"
            
            # Get the class template
            template = self.template_manager.get_template('class')
            
            # Render the class
            class_code = template.render(
                name=spec.name,
                inheritance=inheritance,
                docstring=docstring,
                body=body
            )
            
            # Add decorators if present
            if decorators:
                class_code = decorators + class_code
            
            # Clean and return the generated code
            return self.formatter.clean_code(class_code)
            
        except CodeGenerationError:
            raise
        except Exception as e:
            raise CodeGenerationError(
                f"Class generation failed: {str(e)}",
                generation_stage="class_generation",
                specification={"name": spec.name, "methods": len(spec.methods)}
            )
    
    def _generate_class_attributes(self, attributes: List[Attribute]) -> str:
        """
        Generate class-level attribute definitions.
        
        Args:
            attributes: List of class attributes
            
        Returns:
            str: Generated attribute definitions
        """
        attr_lines = []
        for attr in attributes:
            if attr.default_value is not None:
                if isinstance(attr.default_value, str):
                    attr_line = f'    {attr.name} = "{attr.default_value}"'
                else:
                    attr_line = f"    {attr.name} = {attr.default_value}"
            else:
                # For attributes without default values, add type annotation
                if attr.attr_type:
                    type_name = getattr(attr.attr_type, '__name__', str(attr.attr_type))
                    attr_line = f"    {attr.name}: {type_name}"
                else:
                    attr_line = f"    {attr.name} = None"
            
            # Add comment if description exists
            if attr.description:
                attr_line += f"  # {attr.description}"
            
            attr_lines.append(attr_line)
        
        return "\n".join(attr_lines)
    
    def _generate_init_method(self, attributes: List[Attribute]) -> str:
        """
        Generate __init__ method for class attributes.
        
        Args:
            attributes: List of class attributes
            
        Returns:
            str: Generated __init__ method
        """
        # Create parameters for __init__ method
        init_params = [Parameter("self")]
        
        for attr in attributes:
            param = Parameter(
                attr.name,
                param_type=attr.attr_type,
                default_value=attr.default_value
            )
            init_params.append(param)
        
        # Create assignments in __init__ body with proper indentation
        assignments = []
        for attr in attributes:
            assignments.append(f"self.{attr.name} = {attr.name}")
        
        # Format body with proper indentation for the template
        if assignments:
            # Join assignments with newlines and proper indentation
            init_body = assignments[0]  # First line doesn't need extra indent
            for assignment in assignments[1:]:
                init_body += f"\n        {assignment}"  # Additional lines need indent
        else:
            init_body = "pass"
        
        # Create FunctionSpec for __init__
        init_spec = FunctionSpec(
            "__init__",
            parameters=init_params,
            docstring="Initialize the class instance."
        )
        
        # Generate the method using the method template
        parameters = self.formatter.format_parameters(init_params)
        docstring = self.formatter.format_docstring(init_spec.docstring)
        
        method_template = self.template_manager.get_template('method')
        
        return method_template.render(
            indent="    ",
            name="__init__",
            parameters=parameters,
            return_annotation="",
            docstring=docstring,
            body=init_body
        )
    
    def _generate_class_method(self, method_spec: FunctionSpec) -> str:
        """
        Generate a class method from a function specification.
        
        Args:
            method_spec: Method specification
            
        Returns:
            str: Generated method code
        """
        # Ensure 'self' is the first parameter if not present
        if not method_spec.parameters or method_spec.parameters[0].name != "self":
            self_param = Parameter("self")
            method_spec.parameters.insert(0, self_param)
        
        # Format method components
        parameters = self.formatter.format_parameters(method_spec.parameters)
        return_annotation = self.formatter.format_return_annotation(method_spec.return_type)
        docstring = self.formatter.format_docstring(method_spec.docstring)
        
        # Generate method body (template handles indentation)
        if method_spec.implementation_notes:
            body_comments = [f"# {note}" for note in method_spec.implementation_notes]
            body = "\\n".join(body_comments) + "\\n" + "pass"
        else:
            body = "# TODO: Implement this method\n        pass"
        
        # Handle async methods
        func_keyword = "async def" if method_spec.is_async else "def"
        
        # Get the method template
        method_template = self.template_manager.get_template('method')
        
        # Render the method
        method_code = method_template.render(
            indent="    ",
            name=method_spec.name,
            parameters=parameters,
            return_annotation=return_annotation,
            docstring=docstring,
            body=body
        )
        
        # Handle async methods by replacing "def" with "async def"
        if method_spec.is_async:
            method_code = method_code.replace(f"    def {method_spec.name}", f"    async def {method_spec.name}", 1)
        
        return method_code
    
    def generate_module(self, spec: ModuleSpec) -> str:
        """
        Generate Python module code from specification.
        
        Args:
            spec: Module specification
            
        Returns:
            str: Generated module code
            
        Raises:
            CodeGenerationError: If generation fails
        """
        try:
            # Validate the specification
            if not spec.name or not spec.name.strip():
                raise CodeGenerationError(
                    "Module name is required",
                    generation_stage="module_validation",
                    specification={"name": spec.name}
                )
            
            # Format module components
            docstring = self.formatter.format_docstring(spec.docstring or f"Module: {spec.name}")
            imports = self.formatter.format_imports(spec.imports)
            
            # Generate constants
            constants = self._generate_module_constants(spec.constants)
            
            # Generate module code parts
            code_parts = []
            
            # Add functions
            if spec.functions:
                function_codes = []
                for func_spec in spec.functions:
                    if func_spec.name == "__main_guard__":
                        # Special handling for main guard
                        guard_code = 'if __name__ == "__main__":\n    main()'
                        function_codes.append(guard_code)
                    else:
                        func_code = self.generate_function(func_spec)
                        function_codes.append(func_code)
                code_parts.extend(function_codes)
            
            # Add classes
            if spec.classes:
                class_codes = []
                for class_spec in spec.classes:
                    class_code = self.generate_class(class_spec)
                    class_codes.append(class_code)
                code_parts.extend(class_codes)
            
            # Join all code parts
            code = "\n\n".join(code_parts) if code_parts else ""
            
            # Get the module template
            template = self.template_manager.get_template('module')
            
            # Render the module
            module_code = template.render(
                docstring=docstring,
                imports=imports,
                constants=constants,
                code=code
            )
            
            # Clean and return the generated code
            return self.formatter.clean_code(module_code)
            
        except CodeGenerationError:
            raise
        except Exception as e:
            raise CodeGenerationError(
                f"Module generation failed: {str(e)}",
                generation_stage="module_generation",
                specification={
                    "name": spec.name,
                    "functions": len(spec.functions),
                    "classes": len(spec.classes)
                }
            )
    
    def _generate_module_constants(self, constants: List[Constant]) -> str:
        """
        Generate module-level constants.
        
        Args:
            constants: List of module constants
            
        Returns:
            str: Generated constants code
        """
        if not constants:
            return ""
        
        const_lines = []
        for const in constants:
            # Format the constant value
            if isinstance(const.value, str):
                value_str = f'"{const.value}"'
            else:
                value_str = str(const.value)
            
            # Create the constant line
            const_line = f"{const.name} = {value_str}"
            
            # Add type annotation if available
            if const.const_type:
                type_name = getattr(const.const_type, '__name__', str(const.const_type))
                const_line = f"{const.name}: {type_name} = {value_str}"
            
            # Add comment if description exists
            if const.description:
                const_line += f"  # {const.description}"
            
            const_lines.append(const_line)
        
        return "\n".join(const_lines)
    
    def generate_application(self, spec: ApplicationSpec) -> Dict[str, str]:
        """
        Generate complete application structure from specification.
        
        Args:
            spec: Application specification
            
        Returns:
            Dict[str, str]: Dictionary mapping file paths to generated content
            
        Raises:
            CodeGenerationError: If generation fails
        """
        try:
            # Validate the specification
            if not spec.name or not spec.name.strip():
                raise CodeGenerationError(
                    "Application name is required",
                    generation_stage="application_validation",
                    specification={"name": spec.name}
                )
            
            generated_files = {}
            
            # Generate main entry point file
            if spec.main_function or spec.entry_point:
                main_content = self._generate_main_file(spec)
                generated_files[spec.entry_point] = main_content
            
            # Generate all modules
            for module_spec in spec.modules:
                module_content = self.generate_module(module_spec)
                module_filename = f"{module_spec.name}.py"
                generated_files[module_filename] = module_content
            
            # Generate setup.py
            setup_content = self._generate_setup_file(spec)
            generated_files["setup.py"] = setup_content
            
            # Generate requirements.txt
            requirements_content = self._generate_requirements_file(spec)
            generated_files["requirements.txt"] = requirements_content
            
            # Generate README.md
            readme_content = self._generate_readme_file(spec)
            generated_files["README.md"] = readme_content
            
            # Generate configuration files
            for config_filename, config_content in spec.config_files.items():
                generated_files[config_filename] = config_content
            
            # Generate __init__.py for package structure
            if spec.modules:
                init_content = self._generate_init_file(spec)
                generated_files["__init__.py"] = init_content
            
            return generated_files
            
        except CodeGenerationError:
            raise
        except Exception as e:
            raise CodeGenerationError(
                f"Application generation failed: {str(e)}",
                generation_stage="application_generation",
                specification={"name": spec.name, "modules": len(spec.modules)}
            )
    
    def _generate_main_file(self, spec: ApplicationSpec) -> str:
        """
        Generate the main entry point file for the application.
        
        Args:
            spec: Application specification
            
        Returns:
            str: Generated main file content
        """
        # Create imports for modules
        imports = []
        for module_spec in spec.modules:
            if module_spec.functions or module_spec.classes:
                imports.append(Import(module_spec.name, is_from_import=False))
        
        # Create main function if not provided
        main_function = spec.main_function
        if not main_function:
            main_function = FunctionSpec(
                name="main",
                parameters=[],
                return_type=None,
                docstring="Main entry point for the application.",
                implementation_notes=[
                    "Initialize the application",
                    "Set up configuration",
                    "Start main application logic"
                ]
            )
        
        # Create module spec for main file
        main_module = ModuleSpec(
            name="main",
            imports=imports,
            functions=[main_function],
            docstring=f"{spec.name}\n\n{spec.description}"
        )
        
        # Add main guard function
        main_guard = FunctionSpec(name="__main_guard__")
        main_module.functions.append(main_guard)
        
        return self.generate_module(main_module)
    
    def _generate_setup_file(self, spec: ApplicationSpec) -> str:
        """
        Generate setup.py file for the application.
        
        Args:
            spec: Application specification
            
        Returns:
            str: Generated setup.py content
        """
        # Extract package info with defaults
        package_info = spec.package_info
        name = package_info.get("name", spec.name)
        version = package_info.get("version", "0.1.0")
        author = package_info.get("author", "Generated by Python Code Agent")
        author_email = package_info.get("author_email", "")
        description = package_info.get("description", spec.description)
        url = package_info.get("url", "")
        
        # Generate dependencies list
        install_requires = [dep.name for dep in spec.dependencies if not dep.is_standard_library]
        
        setup_content = f'''"""
Setup configuration for {name}.
"""

from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

setup(
    name="{name}",
    version="{version}",
    author="{author}",
    author_email="{author_email}",
    description="{description}",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="{url}",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 3 - Alpha",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: {spec.license_type} License",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: {spec.python_version}",
    ],
    python_requires=">={spec.python_version}",
    install_requires={install_requires},
    entry_points={{
        "console_scripts": [
            "{name}={spec.entry_point.replace('.py', '')}:main",
        ],
    }},
)'''
        
        return self.formatter.clean_code(setup_content)
    
    def _generate_requirements_file(self, spec: ApplicationSpec) -> str:
        """
        Generate requirements.txt file for the application.
        
        Args:
            spec: Application specification
            
        Returns:
            str: Generated requirements.txt content
        """
        requirements = []
        
        for dep in spec.dependencies:
            if not dep.is_standard_library:
                if dep.version:
                    requirements.append(f"{dep.name}=={dep.version}")
                else:
                    requirements.append(dep.name)
        
        return "\n".join(requirements)
    
    def _generate_readme_file(self, spec: ApplicationSpec) -> str:
        """
        Generate README.md file for the application.
        
        Args:
            spec: Application specification
            
        Returns:
            str: Generated README.md content
        """
        if spec.readme_content:
            return spec.readme_content
        
        # Generate default README content
        readme_content = f"""# {spec.name}

{spec.description}

## Installation

```bash
pip install -r requirements.txt
```

## Usage

```bash
python {spec.entry_point}
```

## Project Structure

"""
        
        # Add project structure information
        if spec.project_structure:
            for directory, files in spec.project_structure.items():
                readme_content += f"- `{directory}/`\n"
                for file in files:
                    readme_content += f"  - `{file}`\n"
        else:
            # Generate basic structure from modules
            readme_content += f"- `{spec.entry_point}` - Main entry point\n"
            for module_spec in spec.modules:
                readme_content += f"- `{module_spec.name}.py` - {module_spec.docstring or 'Module'}\n"
        
        readme_content += f"""
## Dependencies

"""
        
        # Add dependencies information
        if spec.dependencies:
            for dep in spec.dependencies:
                if not dep.is_standard_library:
                    version_info = f" ({dep.version})" if dep.version else ""
                    readme_content += f"- {dep.name}{version_info}\n"
        else:
            readme_content += "No external dependencies required.\n"
        
        readme_content += f"""
## License

This project is licensed under the {spec.license_type} License.
"""
        
        return readme_content
    
    def _generate_init_file(self, spec: ApplicationSpec) -> str:
        """
        Generate __init__.py file for the application package.
        
        Args:
            spec: Application specification
            
        Returns:
            str: Generated __init__.py content
        """
        init_content = f'''"""
{spec.name} - {spec.description}
"""

__version__ = "{spec.package_info.get('version', '0.1.0')}"
__author__ = "{spec.package_info.get('author', 'Generated by Python Code Agent')}"

'''
        
        # Add imports for main modules/classes
        imports = []
        for module_spec in spec.modules:
            # Import main classes and functions from each module
            if module_spec.classes:
                for class_spec in module_spec.classes:
                    imports.append(f"from .{module_spec.name} import {class_spec.name}")
            
            # Import main functions (excluding private ones)
            if module_spec.functions:
                public_functions = [f for f in module_spec.functions 
                                  if not f.name.startswith('_') and f.name != '__main_guard__']
                if public_functions:
                    func_names = [f.name for f in public_functions]
                    imports.append(f"from .{module_spec.name} import {', '.join(func_names)}")
        
        if imports:
            init_content += "\n".join(imports) + "\n\n"
        
        # Add __all__ list
        all_exports = []
        for module_spec in spec.modules:
            if module_spec.classes:
                all_exports.extend([class_spec.name for class_spec in module_spec.classes])
            if module_spec.functions:
                public_functions = [f.name for f in module_spec.functions 
                                  if not f.name.startswith('_') and f.name != '__main_guard__']
                all_exports.extend(public_functions)
        
        if all_exports:
            init_content += f"__all__ = {all_exports}\n"
        
        return self.formatter.clean_code(init_content)
    
    def _generate_placeholder_body(self, description: str = "", indent_level: int = 0) -> str:
        """
        Generate a placeholder body for functions/methods.
        
        Args:
            description: Optional description for the placeholder
            indent_level: Number of spaces to indent (0 for functions, 4 for methods)
            
        Returns:
            str: Placeholder body code
        """
        indent = " " * indent_level if indent_level > 0 else ""
        
        if description:
            body = f'# TODO: Implement {description}\n{indent}pass'
        else:
            body = f'# TODO: Implement this function\n{indent}pass'
        
        return body