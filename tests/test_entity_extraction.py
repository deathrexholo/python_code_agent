"""
Tests for entity extraction functionality in the requirement parser.
"""

import unittest
from python_code_agent.parser.requirement_parser import RequirementParser
from python_code_agent.models import Entity, CodeType


class TestEntityExtraction(unittest.TestCase):
    """Test cases for entity extraction from natural language requirements."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.parser = RequirementParser()
    
    def test_extract_function_entities(self):
        """Test extraction of function-related entities."""
        text = """
        Create a function called calculate_average that takes a list of numbers 
        as input and returns the average value. The function should handle 
        empty lists by returning None.
        """
        
        entities = self.parser._extract_entities(text.lower())
        
        # Verify function name is extracted
        function_entities = [e for e in entities if e.entity_type == 'function']
        self.assertEqual(len(function_entities), 1)
        self.assertEqual(function_entities[0].name, 'calculate_average')
        
        # Verify parameter is extracted
        param_entities = [e for e in entities if e.entity_type == 'parameter']
        self.assertGreaterEqual(len(param_entities), 1)
        self.assertTrue(any(p.name == 'numbers' for p in param_entities))
    
    def test_extract_class_entities(self):
        """Test extraction of class-related entities."""
        text = """
        Create a class called Student with attributes name, age, and gpa. 
        The class should have methods to update_gpa and get_grade_level.
        """
        
        entities = self.parser._extract_entities(text.lower())
        
        # Verify class name is extracted
        class_entities = [e for e in entities if e.entity_type == 'class']
        self.assertEqual(len(class_entities), 1)
        self.assertEqual(class_entities[0].name, 'Student')
        
        # Verify attributes are extracted
        attr_entities = [e for e in entities if e.entity_type == 'attribute']
        attr_names = {e.name for e in attr_entities}
        self.assertIn('name', attr_names)
        self.assertIn('age', attr_names)
        self.assertIn('gpa', attr_names)
        
        # Verify methods are extracted
        method_entities = [e for e in entities if e.entity_type == 'method']
        method_names = {e.name for e in method_entities}
        self.assertIn('update_gpa', method_names)
        self.assertIn('get_grade_level', method_names)
    
    def test_extract_variables(self):
        """Test extraction of variable declarations."""
        text = """
        Initialize a variable called max_retries with value 3. 
        Create a list called valid_options containing 'yes' and 'no'.
        """
        
        entities = self.parser._extract_entities(text.lower())
        
        # Verify variables are extracted
        var_entities = [e for e in entities if e.entity_type == 'variable']
        var_names = {e.name for e in var_entities}
        
        self.assertIn('max_retries', var_names)
        self.assertIn('valid_options', var_names)
    
    def test_duplicate_entity_handling(self):
        """Test that duplicate entities are handled correctly."""
        text = """
        Create a function called process_data that takes a parameter called data.
        The function should validate the data parameter and return a result.
        """
        
        entities = self.parser._extract_entities(text.lower())
        
        # Verify function is extracted once
        function_entities = [e for e in entities if e.entity_type == 'function']
        self.assertEqual(len(function_entities), 1)
        
        # Verify parameter is extracted once
        param_entities = [e for e in entities if e.entity_type == 'parameter']
        self.assertEqual(len([p for p in param_entities if p.name == 'data']), 1)
    
    def test_complex_entity_extraction(self):
        """Test extraction of multiple entity types in a complex requirement."""
        text = """
        Create a class called ShoppingCart with the following requirements:
        - Attributes: items (list), customer_name (str), is_checked_out (bool)
        - Methods: 
          * add_item(item_name: str, quantity: int, price: float) -> None
          * remove_item(item_name: str) -> bool
          * calculate_total() -> float
          * apply_discount(discount_code: str) -> float
        - The class should handle invalid inputs appropriately.
        """
        
        entities = self.parser._extract_entities(text.lower())
        
        # Verify class name
        class_entities = [e for e in entities if e.entity_type == 'class']
        self.assertEqual(len(class_entities), 1)
        self.assertEqual(class_entities[0].name, 'shoppingcart')
        
        # Verify attributes
        attr_entities = [e for e in entities if e.entity_type == 'attribute']
        attr_names = {e.name for e in attr_entities}
        self.assertIn('items', attr_names)
        self.assertIn('customer_name', attr_names)
        self.assertIn('is_checked_out', attr_names)
        
        # Verify methods
        method_entities = [e for e in entities if e.entity_type == 'method']
        method_names = {e.name for e in method_entities}
        self.assertIn('add_item', method_names)
        self.assertIn('remove_item', method_names)
        self.assertIn('calculate_total', method_names)
        self.assertIn('apply_discount', method_names)
        
        # Verify parameters
        param_entities = [e for e in entities if e.entity_type == 'parameter']
        param_names = {e.name for e in param_entities}
        self.assertIn('item_name', param_names)
        self.assertIn('quantity', param_names)
        self.assertIn('price', param_names)
        self.assertIn('discount_code', param_names)


if __name__ == '__main__':
    unittest.main()
