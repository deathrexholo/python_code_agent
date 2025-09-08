"""
Configuration Manager for the Python Code Agent.

This module provides comprehensive configuration management including
loading, validation, and application of coding standards and preferences.
"""

import json
import yaml
import os
from pathlib import Path
from typing import Dict, Any, Optional, Union
from dataclasses import asdict, fields

from ..models import (
    AgentConfiguration, CodingStandards, OutputPreferences, 
    Template, IntegrationSettings
)
from ..exceptions import ConfigurationError


class ConfigurationManager:
    """
    Manages configuration loading, validation, and application for the Python Code Agent.
    
    Supports multiple configuration formats (JSON, YAML) and provides default
    configurations with validation and error handling.
    """
    
    DEFAULT_CONFIG_NAMES = [
        'python_code_agent.json',
        'python_code_agent.yaml', 
        'python_code_agent.yml',
        '.python_code_agent.json',
        '.python_code_agent.yaml',
        '.python_code_agent.yml'
    ]
    
    def __init__(self, config_path: Optional[str] = None):
        """
        Initialize the configuration manager.
        
        Args:
            config_path: Optional path to configuration file. If None, will search
                        for default configuration files in current directory.
        """
        self._config: Optional[AgentConfiguration] = None
        self._config_path: Optional[str] = config_path
        self._default_templates: Dict[str, Template] = {}
        self._initialize_default_templates()
    
    def load_configuration(self, config_path: Optional[str] = None) -> AgentConfiguration:
        """
        Load configuration from file or create default configuration.
        
        Args:
            config_path: Optional path to configuration file
            
        Returns:
            AgentConfiguration: Loaded or default configuration
            
        Raises:
            ConfigurationError: If configuration file is invalid
        """
        if config_path:
            self._config_path = config_path
        
        # Try to load from specified path or find default config
        config_data = None
        if self._config_path and os.path.exists(self._config_path):
            config_data = self._load_config_file(self._config_path)
        else:
            # Search for default configuration files
            for config_name in self.DEFAULT_CONFIG_NAMES:
                if os.path.exists(config_name):
                    config_data = self._load_config_file(config_name)
                    self._config_path = config_name
                    break
        
        if config_data:
            self._config = self._parse_configuration(config_data)
        else:
            # Create default configuration
            self._config = self._create_default_configuration()
        
        # Validate configuration
        self._validate_configuration(self._config)
        
        return self._config
    
    def save_configuration(self, config: AgentConfiguration, 
                          config_path: Optional[str] = None) -> None:
        """
        Save configuration to file.
        
        Args:
            config: Configuration to save
            config_path: Optional path to save configuration. If None, uses
                        current config path or default name.
                        
        Raises:
            ConfigurationError: If unable to save configuration
        """
        if config_path:
            self._config_path = config_path
        elif not self._config_path:
            self._config_path = 'python_code_agent.json'
        
        try:
            config_dict = self._config_to_dict(config)
            
            # Determine file format from extension
            path = Path(self._config_path)
            if path.suffix.lower() in ['.yaml', '.yml']:
                with open(self._config_path, 'w', encoding='utf-8') as f:
                    yaml.dump(config_dict, f, default_flow_style=False, indent=2)
            else:
                with open(self._config_path, 'w', encoding='utf-8') as f:
                    json.dump(config_dict, f, indent=2, ensure_ascii=False)
                    
        except Exception as e:
            raise ConfigurationError(f"Failed to save configuration: {e}")
    
    def get_configuration(self) -> AgentConfiguration:
        """
        Get current configuration, loading default if none exists.
        
        Returns:
            AgentConfiguration: Current configuration
        """
        if self._config is None:
            self._config = self.load_configuration()
        return self._config
    
    def apply_coding_standards(self, config: AgentConfiguration) -> CodingStandards:
        """
        Extract and validate coding standards from configuration.
        
        Args:
            config: Agent configuration
            
        Returns:
            CodingStandards: Validated coding standards
        """
        standards = config.coding_standards
        
        # Validate coding standards
        if standards.max_line_length < 50 or standards.max_line_length > 200:
            raise ConfigurationError(
                f"Invalid max_line_length: {standards.max_line_length}. "
                "Must be between 50 and 200."
            )
        
        if standards.indent_size < 1 or standards.indent_size > 8:
            raise ConfigurationError(
                f"Invalid indent_size: {standards.indent_size}. "
                "Must be between 1 and 8."
            )
        
        if standards.quote_style not in ['single', 'double']:
            raise ConfigurationError(
                f"Invalid quote_style: {standards.quote_style}. "
                "Must be 'single' or 'double'."
            )
        
        if standards.docstring_style not in ['google', 'numpy', 'sphinx']:
            raise ConfigurationError(
                f"Invalid docstring_style: {standards.docstring_style}. "
                "Must be 'google', 'numpy', or 'sphinx'."
            )
        
        return standards
    
    def get_output_preferences(self, config: AgentConfiguration) -> OutputPreferences:
        """
        Extract and validate output preferences from configuration.
        
        Args:
            config: Agent configuration
            
        Returns:
            OutputPreferences: Validated output preferences
        """
        preferences = config.output_preferences
        
        # Validate test framework
        if preferences.test_framework not in ['unittest', 'pytest']:
            raise ConfigurationError(
                f"Invalid test_framework: {preferences.test_framework}. "
                "Must be 'unittest' or 'pytest'."
            )
        
        return preferences
    
    def validate_python_version(self, version: str) -> bool:
        """
        Validate Python version string.
        
        Args:
            version: Python version string (e.g., "3.8", "3.9.1")
            
        Returns:
            bool: True if version is valid
            
        Raises:
            ConfigurationError: If version is invalid
        """
        try:
            parts = version.split('.')
            if len(parts) < 2 or len(parts) > 3:
                raise ValueError("Invalid version format")
            
            major = int(parts[0])
            minor = int(parts[1])
            
            if major != 3:
                raise ConfigurationError(f"Unsupported Python major version: {major}")
            
            if minor < 6:
                raise ConfigurationError(f"Unsupported Python minor version: {minor}")
            
            if len(parts) == 3:
                patch = int(parts[2])
                if patch < 0:
                    raise ValueError("Invalid patch version")
            
            return True
            
        except ValueError as e:
            raise ConfigurationError(f"Invalid Python version format '{version}': {e}")
    
    def get_default_templates(self) -> Dict[str, Template]:
        """
        Get default code generation templates.
        
        Returns:
            Dict[str, Template]: Default templates by name
        """
        return self._default_templates.copy()
    
    def add_custom_template(self, template: Template) -> None:
        """
        Add a custom template to the configuration.
        
        Args:
            template: Template to add
        """
        if self._config is None:
            self._config = self.load_configuration()
        
        self._config.custom_templates[template.name] = template
    
    def _load_config_file(self, config_path: str) -> Dict[str, Any]:
        """Load configuration data from file."""
        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                if config_path.endswith(('.yaml', '.yml')):
                    return yaml.safe_load(f) or {}
                else:
                    return json.load(f)
        except Exception as e:
            raise ConfigurationError(f"Failed to load configuration from {config_path}: {e}")
    
    def _parse_configuration(self, config_data: Dict[str, Any]) -> AgentConfiguration:
        """Parse configuration data into AgentConfiguration object."""
        try:
            # Extract nested configurations
            coding_standards_data = config_data.get('coding_standards', {})
            output_preferences_data = config_data.get('output_preferences', {})
            integration_settings_data = config_data.get('integration_settings', {})
            custom_templates_data = config_data.get('custom_templates', {})
            
            # Create nested objects
            coding_standards = CodingStandards(**coding_standards_data)
            output_preferences = OutputPreferences(**output_preferences_data)
            integration_settings = IntegrationSettings(**integration_settings_data)
            
            # Parse custom templates
            custom_templates = {}
            for name, template_data in custom_templates_data.items():
                if isinstance(template_data, dict):
                    custom_templates[name] = Template(name=name, **template_data)
            
            # Create main configuration
            config = AgentConfiguration(
                coding_standards=coding_standards,
                output_preferences=output_preferences,
                integration_settings=integration_settings,
                custom_templates=custom_templates,
                python_version=config_data.get('python_version', '3.8'),
                enable_optimization=config_data.get('enable_optimization', True),
                enable_validation=config_data.get('enable_validation', True),
                enable_testing=config_data.get('enable_testing', True),
                debug_mode=config_data.get('debug_mode', False),
                log_level=config_data.get('log_level', 'INFO'),
                template_directory=config_data.get('template_directory'),
                output_directory=config_data.get('output_directory'),
                config_file_path=self._config_path
            )
            
            return config
            
        except Exception as e:
            raise ConfigurationError(f"Failed to parse configuration: {e}")
    
    def _create_default_configuration(self) -> AgentConfiguration:
        """Create default configuration."""
        return AgentConfiguration(
            custom_templates=self._default_templates.copy(),
            config_file_path=self._config_path
        )
    
    def _validate_configuration(self, config: AgentConfiguration) -> None:
        """Validate configuration object."""
        # Validate Python version
        self.validate_python_version(config.python_version)
        
        # Validate coding standards
        self.apply_coding_standards(config)
        
        # Validate output preferences
        self.get_output_preferences(config)
        
        # Validate log level
        valid_log_levels = ['DEBUG', 'INFO', 'WARNING', 'ERROR', 'CRITICAL']
        if config.log_level not in valid_log_levels:
            raise ConfigurationError(
                f"Invalid log_level: {config.log_level}. "
                f"Must be one of: {', '.join(valid_log_levels)}"
            )
    
    def _config_to_dict(self, config: AgentConfiguration) -> Dict[str, Any]:
        """Convert configuration object to dictionary for serialization."""
        config_dict = asdict(config)
        
        # Convert custom templates to serializable format
        if 'custom_templates' in config_dict:
            templates_dict = {}
            for name, template in config_dict['custom_templates'].items():
                if hasattr(template, '__dict__'):
                    templates_dict[name] = asdict(template)
                else:
                    templates_dict[name] = template
            config_dict['custom_templates'] = templates_dict
        
        return config_dict
    
    def _initialize_default_templates(self) -> None:
        """Initialize default code generation templates."""
        self._default_templates = {
            'function': Template(
                name='function',
                content='''def {name}({parameters}){return_type}:
    """
    {docstring}
    """
    {body}''',
                template_type='function',
                variables=['name', 'parameters', 'return_type', 'docstring', 'body'],
                description='Default function template'
            ),
            
            'class': Template(
                name='class',
                content='''class {name}{inheritance}:
    """
    {docstring}
    """
    
    def __init__(self{init_parameters}):
        """Initialize {name}."""
        {init_body}
    
    {methods}''',
                template_type='class',
                variables=['name', 'inheritance', 'docstring', 'init_parameters', 'init_body', 'methods'],
                description='Default class template'
            ),
            
            'module': Template(
                name='module',
                content='''"""
{docstring}
"""

{imports}

{constants}

{functions}

{classes}''',
                template_type='module',
                variables=['docstring', 'imports', 'constants', 'functions', 'classes'],
                description='Default module template'
            ),
            
            'test': Template(
                name='test',
                content='''import unittest
{additional_imports}

class Test{class_name}(unittest.TestCase):
    """Test cases for {class_name}."""
    
    def setUp(self):
        """Set up test fixtures."""
        {setup_code}
    
    {test_methods}

if __name__ == '__main__':
    unittest.main()''',
                template_type='test',
                variables=['additional_imports', 'class_name', 'setup_code', 'test_methods'],
                description='Default test template'
            )
        }