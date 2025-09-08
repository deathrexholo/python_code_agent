"""
Unit tests for the ConfigurationManager class.

Tests configuration loading, validation, and management functionality.
"""

import unittest
import tempfile
import json
import yaml
import os
from pathlib import Path
from unittest.mock import patch, mock_open

from python_code_agent.config.configuration_manager import ConfigurationManager
from python_code_agent.models import (
    AgentConfiguration, CodingStandards, OutputPreferences,
    Template, IntegrationSettings
)
from python_code_agent.exceptions import ConfigurationError


class TestConfigurationManager(unittest.TestCase):
    """Test cases for ConfigurationManager."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.config_manager = ConfigurationManager()
        self.temp_dir = tempfile.mkdtemp()
        
    def tearDown(self):
        """Clean up test fixtures."""
        # Clean up temporary files
        import shutil
        shutil.rmtree(self.temp_dir, ignore_errors=True)
    
    def test_init_without_config_path(self):
        """Test initialization without config path."""
        manager = ConfigurationManager()
        self.assertIsNone(manager._config_path)
        self.assertIsNone(manager._config)
        self.assertIsInstance(manager._default_templates, dict)
        self.assertGreater(len(manager._default_templates), 0)
    
    def test_init_with_config_path(self):
        """Test initialization with config path."""
        config_path = "/path/to/config.json"
        manager = ConfigurationManager(config_path)
        self.assertEqual(manager._config_path, config_path)
    
    def test_create_default_configuration(self):
        """Test creation of default configuration."""
        config = self.config_manager._create_default_configuration()
        
        self.assertIsInstance(config, AgentConfiguration)
        self.assertIsInstance(config.coding_standards, CodingStandards)
        self.assertIsInstance(config.output_preferences, OutputPreferences)
        self.assertIsInstance(config.integration_settings, IntegrationSettings)
        self.assertEqual(config.python_version, "3.8")
        self.assertTrue(config.enable_optimization)
        self.assertTrue(config.enable_validation)
        self.assertTrue(config.enable_testing)
    
    def test_load_configuration_default(self):
        """Test loading default configuration when no file exists."""
        with patch('os.path.exists', return_value=False):
            config = self.config_manager.load_configuration()
            
        self.assertIsInstance(config, AgentConfiguration)
        self.assertEqual(config.python_version, "3.8")
    
    def test_load_configuration_from_json(self):
        """Test loading configuration from JSON file."""
        config_data = {
            "python_version": "3.9",
            "enable_optimization": False,
            "coding_standards": {
                "max_line_length": 100,
                "quote_style": "single"
            },
            "output_preferences": {
                "test_framework": "pytest"
            }
        }
        
        config_file = os.path.join(self.temp_dir, "test_config.json")
        with open(config_file, 'w') as f:
            json.dump(config_data, f)
        
        config = self.config_manager.load_configuration(config_file)
        
        self.assertEqual(config.python_version, "3.9")
        self.assertFalse(config.enable_optimization)
        self.assertEqual(config.coding_standards.max_line_length, 100)
        self.assertEqual(config.coding_standards.quote_style, "single")
        self.assertEqual(config.output_preferences.test_framework, "pytest")
    
    def test_load_configuration_from_yaml(self):
        """Test loading configuration from YAML file."""
        config_data = {
            "python_version": "3.10",
            "debug_mode": True,
            "coding_standards": {
                "max_line_length": 120,
                "docstring_style": "numpy"
            }
        }
        
        config_file = os.path.join(self.temp_dir, "test_config.yaml")
        with open(config_file, 'w') as f:
            yaml.dump(config_data, f)
        
        config = self.config_manager.load_configuration(config_file)
        
        self.assertEqual(config.python_version, "3.10")
        self.assertTrue(config.debug_mode)
        self.assertEqual(config.coding_standards.max_line_length, 120)
        self.assertEqual(config.coding_standards.docstring_style, "numpy")
    
    def test_load_configuration_invalid_file(self):
        """Test loading configuration from invalid file."""
        config_file = os.path.join(self.temp_dir, "invalid.json")
        with open(config_file, 'w') as f:
            f.write("invalid json content")
        
        with self.assertRaises(ConfigurationError):
            self.config_manager.load_configuration(config_file)
    
    def test_save_configuration_json(self):
        """Test saving configuration to JSON file."""
        config = AgentConfiguration(python_version="3.9")
        config_file = os.path.join(self.temp_dir, "save_test.json")
        
        self.config_manager.save_configuration(config, config_file)
        
        self.assertTrue(os.path.exists(config_file))
        with open(config_file, 'r') as f:
            saved_data = json.load(f)
        
        self.assertEqual(saved_data["python_version"], "3.9")
    
    def test_save_configuration_yaml(self):
        """Test saving configuration to YAML file."""
        config = AgentConfiguration(python_version="3.10", debug_mode=True)
        config_file = os.path.join(self.temp_dir, "save_test.yaml")
        
        self.config_manager.save_configuration(config, config_file)
        
        self.assertTrue(os.path.exists(config_file))
        with open(config_file, 'r') as f:
            saved_data = yaml.safe_load(f)
        
        self.assertEqual(saved_data["python_version"], "3.10")
        self.assertTrue(saved_data["debug_mode"])
    
    def test_validate_python_version_valid(self):
        """Test validation of valid Python versions."""
        valid_versions = ["3.6", "3.7", "3.8", "3.9", "3.10", "3.11", "3.12"]
        
        for version in valid_versions:
            self.assertTrue(self.config_manager.validate_python_version(version))
    
    def test_validate_python_version_with_patch(self):
        """Test validation of Python versions with patch numbers."""
        valid_versions = ["3.8.10", "3.9.7", "3.10.0"]
        
        for version in valid_versions:
            self.assertTrue(self.config_manager.validate_python_version(version))
    
    def test_validate_python_version_invalid(self):
        """Test validation of invalid Python versions."""
        invalid_versions = [
            "2.7",      # Python 2
            "3.5",      # Too old
            "4.0",      # Future version
            "3",        # Missing minor version
            "3.8.x",    # Invalid format
            "invalid"   # Not a version
        ]
        
        for version in invalid_versions:
            with self.assertRaises(ConfigurationError):
                self.config_manager.validate_python_version(version)
    
    def test_apply_coding_standards_valid(self):
        """Test applying valid coding standards."""
        config = AgentConfiguration()
        config.coding_standards.max_line_length = 100
        config.coding_standards.quote_style = "single"
        
        standards = self.config_manager.apply_coding_standards(config)
        
        self.assertEqual(standards.max_line_length, 100)
        self.assertEqual(standards.quote_style, "single")
    
    def test_apply_coding_standards_invalid_line_length(self):
        """Test applying coding standards with invalid line length."""
        config = AgentConfiguration()
        config.coding_standards.max_line_length = 30  # Too short
        
        with self.assertRaises(ConfigurationError):
            self.config_manager.apply_coding_standards(config)
    
    def test_apply_coding_standards_invalid_quote_style(self):
        """Test applying coding standards with invalid quote style."""
        config = AgentConfiguration()
        config.coding_standards.quote_style = "triple"  # Invalid
        
        with self.assertRaises(ConfigurationError):
            self.config_manager.apply_coding_standards(config)
    
    def test_get_output_preferences_valid(self):
        """Test getting valid output preferences."""
        config = AgentConfiguration()
        config.output_preferences.test_framework = "pytest"
        
        preferences = self.config_manager.get_output_preferences(config)
        
        self.assertEqual(preferences.test_framework, "pytest")
    
    def test_get_output_preferences_invalid_framework(self):
        """Test getting output preferences with invalid test framework."""
        config = AgentConfiguration()
        config.output_preferences.test_framework = "invalid"
        
        with self.assertRaises(ConfigurationError):
            self.config_manager.get_output_preferences(config)
    
    def test_get_default_templates(self):
        """Test getting default templates."""
        templates = self.config_manager.get_default_templates()
        
        self.assertIsInstance(templates, dict)
        self.assertIn('function', templates)
        self.assertIn('class', templates)
        self.assertIn('module', templates)
        self.assertIn('test', templates)
        
        # Verify template structure
        function_template = templates['function']
        self.assertIsInstance(function_template, Template)
        self.assertEqual(function_template.name, 'function')
        self.assertEqual(function_template.template_type, 'function')
        self.assertIn('name', function_template.variables)
    
    def test_add_custom_template(self):
        """Test adding custom template."""
        custom_template = Template(
            name="custom_function",
            content="def {name}(): pass",
            template_type="function",
            variables=["name"]
        )
        
        self.config_manager.add_custom_template(custom_template)
        config = self.config_manager.get_configuration()
        
        self.assertIn("custom_function", config.custom_templates)
        self.assertEqual(config.custom_templates["custom_function"], custom_template)
    
    def test_get_configuration_loads_default(self):
        """Test that get_configuration loads default when none exists."""
        with patch('os.path.exists', return_value=False):
            config = self.config_manager.get_configuration()
        
        self.assertIsInstance(config, AgentConfiguration)
        self.assertEqual(config.python_version, "3.8")
    
    def test_validate_configuration_invalid_log_level(self):
        """Test validation with invalid log level."""
        config = AgentConfiguration(log_level="INVALID")
        
        with self.assertRaises(ConfigurationError):
            self.config_manager._validate_configuration(config)
    
    def test_config_to_dict(self):
        """Test converting configuration to dictionary."""
        config = AgentConfiguration(python_version="3.9")
        config_dict = self.config_manager._config_to_dict(config)
        
        self.assertIsInstance(config_dict, dict)
        self.assertEqual(config_dict["python_version"], "3.9")
        self.assertIn("coding_standards", config_dict)
        self.assertIn("output_preferences", config_dict)
    
    def test_parse_configuration_with_custom_templates(self):
        """Test parsing configuration with custom templates."""
        config_data = {
            "python_version": "3.9",
            "custom_templates": {
                "my_template": {
                    "content": "template content",
                    "template_type": "function",
                    "variables": ["var1", "var2"]
                }
            }
        }
        
        config = self.config_manager._parse_configuration(config_data)
        
        self.assertIn("my_template", config.custom_templates)
        template = config.custom_templates["my_template"]
        self.assertEqual(template.content, "template content")
        self.assertEqual(template.template_type, "function")
        self.assertEqual(template.variables, ["var1", "var2"])


if __name__ == '__main__':
    unittest.main()