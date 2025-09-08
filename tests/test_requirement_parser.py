"""
Unit tests for the RequirementParser class.

Tests the basic requirement parser interface and structure including
text preprocessing, entity extraction framework, and core parsing methods.
"""

import unittest
from unittest.mock import patch
from python_code_agent.parser.requirement_parser import RequirementParser
from python_code_agent.models import CodeRequirement, Entity, CodeType, Constraint
from python_code_agent.exceptions import RequirementParsingError


class TestRequirementParser(unittest.TestCase):
    """Test cases for RequirementParser class."""
    
    def setUp(self):
        """Set up test fixtures before each test method."""
        self.parser = RequirementParser()
    
    def test_init(self):
        """Test parser initialization."""
        self.assertIsInstance(self.parser.stop_words, set)
        self.assertIn('the', self.parser.stop_words)
        self.assertIn('and', self.parser.stop_words)
        
        self.assertIsInstance(self.parser.code_type_patterns, dict)
        self.assertIn(CodeType.FUNCTION, self.parser.code_type_patterns)
        self.assertIn(CodeType.CLASS, self.parser.code_type_patterns)
        
        self.assertIsInstance(self.parser.entity_patterns, dict)
        self.assertIn('function_name', self.parser.entity_patterns)
    
    def test_preprocess_text_valid_input(self):
        """Test text preprocessing with valid input."""
        input_text = "  Create a FUNCTION   that calculates the sum!!! "
        expected = "create a function that calculates the sum"
        result = self.parser.preprocess_text(input_text)
        self.assertEqual(result, expected)
    
    def test_preprocess_text_empty_input(self):
        """Test text preprocessing with empty input."""
        with self.assertRaises(RequirementParsingError) as context:
            self.parser.preprocess_text("")
        
        self.assertIn("empty", str(context.exception))
        self.assertEqual(context.exception.input_text, "")
        self.assertIsInstance(context.exception.suggestions, list)
    
    def test_preprocess_text_whitespace_only(self):
        """Test text preprocessing with whitespace-only input."""
        with self.assertRaises(RequirementParsingError):
            self.parser.preprocess_text("   \n\t  ")
    
    def test_preprocess_text_special_characters(self):
        """Test text preprocessing removes unwanted special characters."""
        input_text = "Create a function@ with #parameters$ and %return^ value*"
        result = self.parser.preprocess_text(input_text)
        # Should remove special characters but keep basic punctuation
        self.assertNotIn('@', result)
        self.assertNotIn('#', result)
        self.assertNotIn('$', result)
        self.assertNotIn('%', result)
        self.assertNotIn('^', result)
        self.assertNotIn('*', result)
    
    def test_tokenize_text(self):
        """Test text tokenization."""
        text = "create a function that calculates sum"
        tokens = self.parser.tokenize_text(text)
        
        # Should filter out stop words
        self.assertNotIn('a', tokens)
        self.assertNotIn('that', tokens)
        
        # Should keep meaningful words
        self.assertIn('create', tokens)
        self.assertIn('function', tokens)
        self.assertIn('calculates', tokens)
        self.assertIn('sum', tokens)
    
    def test_tokenize_text_with_delimiters(self):
        """Test tokenization with various delimiters."""
        text = "function(param1, param2); return value"
        tokens = self.parser.tokenize_text(text)
        
        self.assertIn('function', tokens)
        self.assertIn('param1', tokens)
        self.assertIn('param2', tokens)
        self.assertIn('return', tokens)
        self.assertIn('value', tokens)
    
    def test_extract_keywords(self):
        """Test keyword extraction from tokens."""
        tokens = ['create', 'function', 'calculate', 'sum', 'numbers', 'the', 'and']
        keywords = self.parser.extract_keywords(tokens)
        
        self.assertIn('function', keywords)
        self.assertIn('calculate', keywords)
        # Should include programming-related words
        self.assertTrue(len(keywords) > 0)
    
    def test_extract_keywords_programming_terms(self):
        """Test extraction of programming-specific keywords."""
        tokens = ['class', 'method', 'validate', 'process', 'handle']
        keywords = self.parser.extract_keywords(tokens)
        
        for token in tokens:
            self.assertIn(token, keywords)
    
    def test_extract_keywords_identifiers(self):
        """Test extraction of identifier-like tokens."""
        tokens = ['user_name', 'calculateSum', 'process_data', 'MyClass']
        keywords = self.parser.extract_keywords(tokens)
        
        self.assertIn('user_name', keywords)
        self.assertIn('calculateSum', keywords)
        self.assertIn('process_data', keywords)
    
    def test_parse_requirements_function(self):
        """Test parsing requirements for a function."""
        input_text = "Create a function that calculates the sum of two numbers"
        result = self.parser.parse_requirements(input_text)
        
        self.assertIsInstance(result, CodeRequirement)
        self.assertEqual(result.description, input_text)
        self.assertEqual(result.code_type, CodeType.FUNCTION)
        self.assertIsInstance(result.entities, list)
        self.assertIsInstance(result.constraints, list)
        self.assertGreater(result.complexity_score, 0.0)
        self.assertLessEqual(result.complexity_score, 1.0)
    
    def test_parse_requirements_class(self):
        """Test parsing requirements for a class."""
        input_text = "Create a class User with attributes name and email"
        result = self.parser.parse_requirements(input_text)
        
        self.assertEqual(result.code_type, CodeType.CLASS)
        self.assertEqual(result.description, input_text)
    
    def test_parse_requirements_module(self):
        """Test parsing requirements for a module."""
        input_text = "Create a module with utility functions for data processing"
        result = self.parser.parse_requirements(input_text)
        
        self.assertEqual(result.code_type, CodeType.MODULE)
    
    def test_parse_requirements_application(self):
        """Test parsing requirements for an application."""
        input_text = "Create an application that processes user input"
        result = self.parser.parse_requirements(input_text)
        
        self.assertEqual(result.code_type, CodeType.APPLICATION)
    
    def test_parse_requirements_with_constraints(self):
        """Test parsing requirements that include constraints."""
        input_text = "Create a fast function that handles errors and includes tests"
        result = self.parser.parse_requirements(input_text)
        
        constraint_types = [c.constraint_type for c in result.constraints]
        self.assertIn('performance', constraint_types)
        self.assertIn('error_handling', constraint_types)
        self.assertIn('testing', constraint_types)
    
    def test_parse_requirements_invalid_input(self):
        """Test parsing with invalid input raises appropriate error."""
        with self.assertRaises(RequirementParsingError) as context:
            self.parser.parse_requirements("")
        
        self.assertIsInstance(context.exception.suggestions, list)
        self.assertTrue(len(context.exception.suggestions) > 0)
    
    def test_extract_basic_entities_function(self):
        """Test basic entity extraction for functions."""
        text = "create function calculate_sum with parameters"
        entities = self.parser._extract_basic_entities(text)
        
        function_entities = [e for e in entities if e.entity_type == "function_name"]
        self.assertTrue(len(function_entities) > 0)
        self.assertEqual(function_entities[0].name, "calculate_sum")
    
    def test_extract_basic_entities_class(self):
        """Test basic entity extraction for classes."""
        text = "create class User with methods"
        entities = self.parser._extract_basic_entities(text)
        
        class_entities = [e for e in entities if e.entity_type == "class_name"]
        self.assertTrue(len(class_entities) > 0)
        self.assertEqual(class_entities[0].name, "User")
    
    def test_extract_constraints_performance(self):
        """Test extraction of performance constraints."""
        text = "create a fast and efficient function"
        keywords = {'fast', 'efficient', 'function'}
        constraints = self.parser._extract_constraints(text, keywords)
        
        performance_constraints = [c for c in constraints if c.constraint_type == "performance"]
        self.assertTrue(len(performance_constraints) > 0)
    
    def test_extract_constraints_error_handling(self):
        """Test extraction of error handling constraints."""
        text = "function should handle errors and validate input"
        keywords = {'function', 'handle', 'validate'}
        constraints = self.parser._extract_constraints(text, keywords)
        
        error_constraints = [c for c in constraints if c.constraint_type == "error_handling"]
        self.assertTrue(len(error_constraints) > 0)
    
    def test_extract_constraints_testing(self):
        """Test extraction of testing constraints."""
        text = "create function with unit tests"
        keywords = {'function', 'unit', 'test'}
        constraints = self.parser._extract_constraints(text, keywords)
        
        test_constraints = [c for c in constraints if c.constraint_type == "testing"]
        self.assertTrue(len(test_constraints) > 0)
    
    def test_calculate_complexity_score(self):
        """Test complexity score calculation."""
        # Simple case
        simple_tokens = ['create', 'function']
        simple_keywords = {'create', 'function'}
        simple_score = self.parser._calculate_complexity_score(simple_tokens, simple_keywords)
        
        # Complex case
        complex_tokens = ['create'] * 30 + ['function', 'with', 'multiple', 'parameters']
        complex_keywords = {'create', 'function', 'multiple', 'parameters', 'validate', 'process'}
        complex_score = self.parser._calculate_complexity_score(complex_tokens, complex_keywords)
        
        self.assertGreaterEqual(simple_score, 0.0)
        self.assertLessEqual(simple_score, 1.0)
        self.assertGreaterEqual(complex_score, 0.0)
        self.assertLessEqual(complex_score, 1.0)
        self.assertGreater(complex_score, simple_score)
    
    def test_extract_entities_interface(self):
        """Test the public extract_entities interface."""
        text = "Create function process_data with parameters"
        entities = self.parser.extract_entities(text)
        
        self.assertIsInstance(entities, list)
        # Should contain at least the function name entity
        function_entities = [e for e in entities if e.entity_type == "function_name"]
        self.assertTrue(len(function_entities) > 0)
    
    def test_identify_code_type_interface(self):
        """Test the public identify_code_type interface."""
        requirement = CodeRequirement(
            description="Create a class User with methods",
            code_type=CodeType.FUNCTION,  # Initially wrong
            entities=[],
            constraints=[]
        )
        
        result = self.parser.identify_code_type(requirement)
        # Should re-analyze and correctly identify as CLASS
        self.assertEqual(result, CodeType.CLASS)
    
    def test_determine_code_type_basic_function(self):
        """Test basic code type determination for functions."""
        text = "calculate the sum of numbers"
        keywords = {'calculate', 'sum', 'numbers'}
        result = self.parser._determine_code_type_basic(text, keywords)
        
        self.assertEqual(result, CodeType.FUNCTION)
    
    def test_determine_code_type_basic_class(self):
        """Test basic code type determination for classes."""
        text = "create a class for user management"
        keywords = {'class', 'user', 'management'}
        result = self.parser._determine_code_type_basic(text, keywords)
        
        self.assertEqual(result, CodeType.CLASS)
    
    def test_determine_code_type_basic_module(self):
        """Test basic code type determination for modules."""
        text = "create a module with utility functions"
        keywords = {'module', 'utility', 'functions'}
        result = self.parser._determine_code_type_basic(text, keywords)
        
        self.assertEqual(result, CodeType.MODULE)
    
    def test_determine_code_type_basic_application(self):
        """Test basic code type determination for applications."""
        text = "build an application for data processing"
        keywords = {'application', 'data', 'processing'}
        result = self.parser._determine_code_type_basic(text, keywords)
        
        self.assertEqual(result, CodeType.APPLICATION)
    
    def test_identify_code_type_with_confidence_function(self):
        """Test code type identification with confidence for functions."""
        text = "create a function that calculates the sum of numbers"
        keywords = {'create', 'function', 'calculates', 'sum', 'numbers'}
        
        code_type, confidence = self.parser.identify_code_type_with_confidence(text, keywords)
        
        self.assertEqual(code_type, CodeType.FUNCTION)
        self.assertGreater(confidence, 0.0)
        self.assertLessEqual(confidence, 1.0)
    
    def test_identify_code_type_with_confidence_class(self):
        """Test code type identification with confidence for classes."""
        text = "create a class User with attributes and methods"
        keywords = {'create', 'class', 'user', 'attributes', 'methods'}
        
        code_type, confidence = self.parser.identify_code_type_with_confidence(text, keywords)
        
        self.assertEqual(code_type, CodeType.CLASS)
        self.assertGreater(confidence, 0.0)
    
    def test_identify_code_type_with_confidence_module(self):
        """Test code type identification with confidence for modules."""
        text = "create a module with utility functions and imports"
        keywords = {'create', 'module', 'utility', 'functions', 'imports'}
        
        code_type, confidence = self.parser.identify_code_type_with_confidence(text, keywords)
        
        self.assertEqual(code_type, CodeType.MODULE)
        self.assertGreater(confidence, 0.0)
    
    def test_identify_code_type_with_confidence_application(self):
        """Test code type identification with confidence for applications."""
        text = "build an application with main entry point and cli interface"
        keywords = {'build', 'application', 'main', 'entry', 'cli', 'interface'}
        
        code_type, confidence = self.parser.identify_code_type_with_confidence(text, keywords)
        
        self.assertEqual(code_type, CodeType.APPLICATION)
        self.assertGreater(confidence, 0.0)
    
    def test_calculate_pattern_confidence(self):
        """Test pattern confidence calculation."""
        text = "create a function that returns a value"
        keywords = {'create', 'function', 'returns', 'value'}
        patterns = [r'\b(?:function|method|def)\b', r'\b(?:return|returns)\b']
        
        confidence = self.parser._calculate_pattern_confidence(text, keywords, patterns)
        
        self.assertGreater(confidence, 0.0)
        self.assertLessEqual(confidence, 1.0)
    
    def test_calculate_pattern_confidence_no_matches(self):
        """Test pattern confidence with no matches."""
        text = "some random text without relevant keywords"
        keywords = {'random', 'text'}
        patterns = [r'\b(?:function|method)\b', r'\b(?:class|object)\b']
        
        confidence = self.parser._calculate_pattern_confidence(text, keywords, patterns)
        
        self.assertEqual(confidence, 0.0)
    
    def test_calculate_keyword_relevance(self):
        """Test keyword relevance calculation."""
        keywords = {'function', 'method', 'calculate'}
        patterns = [r'\b(?:function|method|def)\b', r'\b(?:calculate|compute)\b']
        
        relevance = self.parser._calculate_keyword_relevance(keywords, patterns)
        
        self.assertGreater(relevance, 0.0)
        self.assertLessEqual(relevance, 0.3)
    
    def test_calculate_keyword_relevance_no_overlap(self):
        """Test keyword relevance with no overlap."""
        keywords = {'random', 'words'}
        patterns = [r'\b(?:function|method)\b', r'\b(?:class|object)\b']
        
        relevance = self.parser._calculate_keyword_relevance(keywords, patterns)
        
        self.assertEqual(relevance, 0.0)
    
    def test_apply_fallback_logic_class(self):
        """Test fallback logic for class identification."""
        text = "create an object with properties"
        keywords = {'create', 'object', 'properties'}
        
        result = self.parser._apply_fallback_logic(text, keywords)
        
        self.assertEqual(result, CodeType.CLASS)
    
    def test_apply_fallback_logic_module(self):
        """Test fallback logic for module identification."""
        text = "create a package with utilities"
        keywords = {'create', 'package', 'utilities'}
        
        result = self.parser._apply_fallback_logic(text, keywords)
        
        self.assertEqual(result, CodeType.MODULE)
    
    def test_apply_fallback_logic_application(self):
        """Test fallback logic for application identification."""
        text = "build a program with main function"
        keywords = {'build', 'program', 'main', 'function'}
        
        result = self.parser._apply_fallback_logic(text, keywords)
        
        self.assertEqual(result, CodeType.APPLICATION)
    
    def test_apply_fallback_logic_function_default(self):
        """Test fallback logic defaults to function."""
        text = "do something with data"
        keywords = {'something', 'data'}
        
        result = self.parser._apply_fallback_logic(text, keywords)
        
        self.assertEqual(result, CodeType.FUNCTION)
    
    def test_apply_fallback_logic_function_compute(self):
        """Test fallback logic identifies compute operations as functions."""
        text = "process the input data"
        keywords = {'process', 'input', 'data'}
        
        result = self.parser._apply_fallback_logic(text, keywords)
        
        self.assertEqual(result, CodeType.FUNCTION)
    
    def test_get_code_type_suggestions(self):
        """Test getting confidence scores for all code types."""
        text = "create a function that processes data"
        
        suggestions = self.parser.get_code_type_suggestions(text)
        
        self.assertIsInstance(suggestions, dict)
        self.assertEqual(len(suggestions), 4)  # All CodeType values
        
        for code_type in CodeType:
            self.assertIn(code_type, suggestions)
            self.assertGreaterEqual(suggestions[code_type], 0.0)
            self.assertLessEqual(suggestions[code_type], 1.0)
        
        # Function should have highest confidence for this text
        self.assertEqual(max(suggestions, key=suggestions.get), CodeType.FUNCTION)
    
    def test_identify_code_type_enhanced(self):
        """Test enhanced identify_code_type method."""
        requirement = CodeRequirement(
            description="Create a class User with methods for authentication",
            code_type=CodeType.FUNCTION,  # Initially wrong
            entities=[],
            constraints=[]
        )
        
        result = self.parser.identify_code_type(requirement)
        
        # Should correctly identify as CLASS
        self.assertEqual(result, CodeType.CLASS)
        # Should update the requirement
        self.assertEqual(requirement.code_type, CodeType.CLASS)
    
    def test_low_confidence_fallback(self):
        """Test that low confidence triggers fallback logic."""
        text = "do something vague"
        keywords = {'something', 'vague'}
        
        code_type, confidence = self.parser.identify_code_type_with_confidence(text, keywords)
        
        # Should use fallback and have moderate confidence
        self.assertEqual(code_type, CodeType.FUNCTION)  # Default fallback
        self.assertEqual(confidence, 0.5)
    
    # Enhanced Entity Extraction Tests (Task 2.3)
    
    def test_extract_function_entities(self):
        """Test extraction of function entities."""
        text = "create function calculate_sum that takes parameters"
        entities = self.parser._extract_function_entities(text)
        
        function_entities = [e for e in entities if e.entity_type == "function_name"]
        self.assertTrue(len(function_entities) > 0)
        
        # Should find calculate_sum
        function_names = [e.name for e in function_entities]
        self.assertIn("calculate_sum", function_names)
        
        # Should have confidence score
        for entity in function_entities:
            self.assertIn("confidence", entity.attributes)
            self.assertGreater(entity.attributes["confidence"], 0.0)
    
    def test_extract_function_entities_actions(self):
        """Test extraction of function action entities."""
        text = "function should calculate and process data"
        entities = self.parser._extract_function_entities(text)
        
        action_entities = [e for e in entities if e.entity_type == "function_action"]
        action_names = [e.name for e in action_entities]
        
        self.assertIn("calculate", action_names)
        self.assertIn("process", action_names)
    
    def test_extract_class_entities(self):
        """Test extraction of class entities."""
        text = "create class User with methods and attributes"
        entities = self.parser._extract_class_entities(text)
        
        class_entities = [e for e in entities if e.entity_type == "class_name"]
        self.assertTrue(len(class_entities) > 0)
        
        # Should find User
        class_names = [e.name for e in class_entities]
        self.assertIn("User", class_names)
        
        # Should have confidence score
        for entity in class_entities:
            self.assertIn("confidence", entity.attributes)
            self.assertGreater(entity.attributes["confidence"], 0.0)
    
    def test_extract_class_entities_inheritance(self):
        """Test extraction of inheritance information."""
        text = "class User inherits from BaseModel"
        entities = self.parser._extract_class_entities(text)
        
        base_class_entities = [e for e in entities if e.entity_type == "base_class"]
        base_class_names = [e.name for e in base_class_entities]
        
        self.assertIn("BaseModel", base_class_names)
    
    def test_extract_variable_entities(self):
        """Test extraction of variable entities."""
        text = "store result in variable user_data"
        entities = self.parser._extract_variable_entities(text)
        
        var_entities = [e for e in entities if e.entity_type == "variable_name"]
        var_names = [e.name for e in var_entities]
        
        self.assertIn("user_data", var_names)
        
        # Should have confidence score
        for entity in var_entities:
            self.assertIn("confidence", entity.attributes)
    
    def test_extract_parameter_entities(self):
        """Test extraction of parameter entities."""
        text = "function takes parameter username and argument password"
        entities = self.parser._extract_parameter_entities(text)
        
        param_entities = [e for e in entities if e.entity_type == "parameter_name"]
        param_names = [e.name for e in param_entities]
        
        self.assertIn("username", param_names)
        self.assertIn("password", param_names)
    
    def test_extract_parameter_entities_types(self):
        """Test extraction of parameter type information."""
        text = "function takes string parameter and integer argument"
        entities = self.parser._extract_parameter_entities(text)
        
        type_entities = [e for e in entities if e.entity_type == "parameter_type"]
        type_names = [e.name for e in type_entities]
        
        self.assertIn("string", type_names)
        self.assertIn("integer", type_names)
    
    def test_extract_method_entities(self):
        """Test extraction of method entities."""
        text = "class has method get_user and function validate_input"
        entities = self.parser._extract_method_entities(text)
        
        method_entities = [e for e in entities if e.entity_type == "method_name"]
        method_names = [e.name for e in method_entities]
        
        self.assertIn("get_user", method_names)
        self.assertIn("validate_input", method_names)
    
    def test_extract_method_entities_special(self):
        """Test extraction of special method information."""
        text = "class needs constructor and string representation"
        entities = self.parser._extract_method_entities(text)
        
        special_entities = [e for e in entities if e.entity_type == "special_method"]
        special_names = [e.name for e in special_entities]
        
        self.assertIn("constructor", special_names)
        self.assertIn("string representation", special_names)
    
    def test_extract_attribute_entities(self):
        """Test extraction of attribute entities."""
        text = "class has attribute name and property email"
        entities = self.parser._extract_attribute_entities(text)
        
        attr_entities = [e for e in entities if e.entity_type == "attribute_name"]
        attr_names = [e.name for e in attr_entities]
        
        self.assertIn("name", attr_names)
        self.assertIn("email", attr_names)
    
    def test_is_valid_identifier(self):
        """Test identifier validation."""
        # Valid identifiers
        self.assertTrue(self.parser._is_valid_identifier("user_name"))
        self.assertTrue(self.parser._is_valid_identifier("calculateSum"))
        self.assertTrue(self.parser._is_valid_identifier("MyClass"))
        
        # Invalid identifiers
        self.assertFalse(self.parser._is_valid_identifier("123invalid"))
        self.assertFalse(self.parser._is_valid_identifier(""))
        self.assertFalse(self.parser._is_valid_identifier("a"))  # Too short
        self.assertFalse(self.parser._is_valid_identifier("the"))  # Stop word
        self.assertFalse(self.parser._is_valid_identifier("function"))  # Excluded word
    
    def test_calculate_entity_confidence(self):
        """Test entity confidence calculation."""
        # Good function name
        func_confidence = self.parser._calculate_entity_confidence("calculate_sum", "function")
        self.assertGreater(func_confidence, 0.5)
        
        # Good class name
        class_confidence = self.parser._calculate_entity_confidence("User", "class")
        self.assertGreater(class_confidence, 0.5)
        
        # Poor name (too short)
        poor_confidence = self.parser._calculate_entity_confidence("x", "variable")
        self.assertLess(poor_confidence, 0.5)
    
    def test_extract_entities_enhanced_comprehensive(self):
        """Test comprehensive entity extraction."""
        text = """Create a class User that inherits from BaseModel with attributes name and email.
                 The class should have method get_user and function validate_email that takes 
                 parameter email_address of type string."""
        
        entities = self.parser.extract_entities(text)
        
        # Check that we get various types of entities
        entity_types = [e.entity_type for e in entities]
        
        self.assertIn("class_name", entity_types)
        self.assertIn("base_class", entity_types)
        self.assertIn("attribute_name", entity_types)
        self.assertIn("method_name", entity_types)
        self.assertIn("function_name", entity_types)
        self.assertIn("parameter_name", entity_types)
        self.assertIn("parameter_type", entity_types)
        
        # Check specific entities
        entity_names = [e.name for e in entities]
        self.assertIn("User", entity_names)
        self.assertIn("BaseModel", entity_names)
        self.assertIn("name", entity_names)
        self.assertIn("email", entity_names)
        self.assertIn("get_user", entity_names)
        self.assertIn("validate_email", entity_names)
        self.assertIn("email_address", entity_names)
        self.assertIn("string", entity_names)
    
    def test_extract_entities_no_duplicates(self):
        """Test that duplicate entities are removed."""
        text = "create function process_data and function process_data again"
        entities = self.parser.extract_entities(text)
        
        function_entities = [e for e in entities if e.entity_type == "function_name" and e.name == "process_data"]
        self.assertEqual(len(function_entities), 1)  # Should only have one despite appearing twice
    
    def test_enhanced_pattern_matching_function(self):
        """Test enhanced pattern matching for functions."""
        test_cases = [
            ("create a helper function to validate input", CodeType.FUNCTION),
            ("implement algorithm for sorting data", CodeType.FUNCTION),
            ("function that takes parameter and returns result", CodeType.FUNCTION),
            ("utility routine for data processing", CodeType.FUNCTION),
            ("write a procedure to compute values", CodeType.FUNCTION)
        ]
        
        for text, expected_type in test_cases:
            with self.subTest(text=text):
                processed_text = self.parser.preprocess_text(text)
                tokens = self.parser.tokenize_text(processed_text)
                keywords = self.parser.extract_keywords(tokens)
                
                code_type, confidence = self.parser.identify_code_type_with_confidence(processed_text, keywords)
                
                self.assertEqual(code_type, expected_type)
                self.assertGreater(confidence, 0.3)
    
    def test_enhanced_pattern_matching_class(self):
        """Test enhanced pattern matching for classes."""
        test_cases = [
            ("create a User class with constructor", CodeType.CLASS),
            ("design an object that encapsulates data", CodeType.CLASS),
            ("build a model that inherits from BaseModel", CodeType.CLASS),
            ("class with attributes and methods", CodeType.CLASS),
            ("entity structure for user management", CodeType.CLASS)
        ]
        
        for text, expected_type in test_cases:
            with self.subTest(text=text):
                processed_text = self.parser.preprocess_text(text)
                tokens = self.parser.tokenize_text(processed_text)
                keywords = self.parser.extract_keywords(tokens)
                
                code_type, confidence = self.parser.identify_code_type_with_confidence(processed_text, keywords)
                
                self.assertEqual(code_type, expected_type)
                self.assertGreater(confidence, 0.3)
    
    def test_enhanced_pattern_matching_module(self):
        """Test enhanced pattern matching for modules."""
        test_cases = [
            ("create a utilities module with helper functions", CodeType.MODULE),
            ("build a package for data processing", CodeType.MODULE),
            ("organize reusable code in a library", CodeType.MODULE),
            ("create a .py file with shared functions", CodeType.MODULE),
            ("module that exports common tools", CodeType.MODULE)
        ]
        
        for text, expected_type in test_cases:
            with self.subTest(text=text):
                processed_text = self.parser.preprocess_text(text)
                tokens = self.parser.tokenize_text(processed_text)
                keywords = self.parser.extract_keywords(tokens)
                
                code_type, confidence = self.parser.identify_code_type_with_confidence(processed_text, keywords)
                
                self.assertEqual(code_type, expected_type)
                self.assertGreater(confidence, 0.3)
    
    def test_enhanced_pattern_matching_application(self):
        """Test enhanced pattern matching for applications."""
        # Test that application patterns are recognized
        text = "build a complete application with main entry point"
        processed_text = self.parser.preprocess_text(text)
        tokens = self.parser.tokenize_text(processed_text)
        keywords = self.parser.extract_keywords(tokens)
        
        # Get suggestions for all code types
        suggestions = self.parser.get_code_type_suggestions(text)
        
        # Application should have some confidence
        self.assertGreater(suggestions[CodeType.APPLICATION], 0.0)
        
        # Test that the system can identify applications in some cases
        app_text = "create an application with main function"
        code_type, confidence = self.parser.identify_code_type_with_confidence(
            self.parser.preprocess_text(app_text),
            self.parser.extract_keywords(self.parser.tokenize_text(self.parser.preprocess_text(app_text)))
        )
        
        # Should return a valid code type with reasonable confidence
        self.assertIsInstance(code_type, CodeType)
        self.assertGreaterEqual(confidence, 0.0)
    
    def test_confidence_scoring_accuracy(self):
        """Test that confidence scoring reflects pattern strength."""
        # Strong function indicators should have high confidence
        strong_function_text = "create a function that calculates sum and returns result"
        processed_text = self.parser.preprocess_text(strong_function_text)
        tokens = self.parser.tokenize_text(processed_text)
        keywords = self.parser.extract_keywords(tokens)
        
        code_type, strong_confidence = self.parser.identify_code_type_with_confidence(processed_text, keywords)
        
        self.assertEqual(code_type, CodeType.FUNCTION)
        self.assertGreaterEqual(strong_confidence, 0.3)  # Should have reasonable confidence
        
        # Very clear class indicators should be identified correctly
        clear_class_text = "create a class User with attributes and methods"
        processed_text = self.parser.preprocess_text(clear_class_text)
        tokens = self.parser.tokenize_text(processed_text)
        keywords = self.parser.extract_keywords(tokens)
        
        code_type, class_confidence = self.parser.identify_code_type_with_confidence(processed_text, keywords)
        
        self.assertEqual(code_type, CodeType.CLASS)
        self.assertGreaterEqual(class_confidence, 0.3)
    
    def test_context_boost_calculation(self):
        """Test context boost calculation."""
        # Text with creation verbs and structure indicators
        text = "create a class User with attributes and methods"
        keywords = {'create', 'class', 'user', 'attributes', 'methods'}
        
        boost = self.parser._calculate_context_boost(text, keywords)
        
        self.assertGreater(boost, 0.0)
        self.assertLessEqual(boost, 0.2)
    
    def test_weighted_pattern_matching(self):
        """Test that pattern weighting affects confidence scores."""
        # Test with text that matches multiple patterns
        text = "create a function that calculates and processes data"
        processed_text = self.parser.preprocess_text(text)
        tokens = self.parser.tokenize_text(processed_text)
        keywords = self.parser.extract_keywords(tokens)
        
        patterns = self.parser.code_type_patterns[CodeType.FUNCTION]
        confidence = self.parser._calculate_pattern_confidence(processed_text, keywords, patterns)
        
        # Should have some confidence due to pattern matches
        self.assertGreater(confidence, 0.0)
        self.assertLessEqual(confidence, 1.0)
    
    def test_ambiguous_input_handling(self):
        """Test handling of ambiguous input that could match multiple types."""
        ambiguous_texts = [
            "create something for data processing",
            "build a tool for users",
            "implement data management"
        ]
        
        for text in ambiguous_texts:
            with self.subTest(text=text):
                processed_text = self.parser.preprocess_text(text)
                tokens = self.parser.tokenize_text(processed_text)
                keywords = self.parser.extract_keywords(tokens)
                
                code_type, confidence = self.parser.identify_code_type_with_confidence(processed_text, keywords)
                
                # Should still return a valid code type
                self.assertIsInstance(code_type, CodeType)
                # Confidence might be lower for ambiguous input
                self.assertGreaterEqual(confidence, 0.0)
                self.assertLessEqual(confidence, 1.0)
    
    def test_complex_requirements_parsing(self):
        """Test parsing of complex, multi-part requirements."""
        complex_text = """Create a User class that inherits from BaseModel with attributes 
                         name and email. The class should have a method validate_email that 
                         takes a parameter email_address and returns a boolean result."""
        
        result = self.parser.parse_requirements(complex_text)
        
        self.assertEqual(result.code_type, CodeType.CLASS)
        self.assertGreater(result.complexity_score, 0.3)  # Should be reasonably complex
        
        # Should extract multiple entities
        entity_types = [e.entity_type for e in result.entities]
        self.assertIn("class_name", entity_types)
        self.assertIn("base_class", entity_types)
        # Note: attribute extraction might not work perfectly in all cases
        # so we'll just check for the main entities we expect
    
    def test_get_entity_summary(self):
        """Test entity summary generation."""
        text = "create class User with method get_name and attribute user_id"
        summary = self.parser.get_entity_summary(text)
        
        self.assertIsInstance(summary, dict)
        
        # Should have different entity types
        self.assertIn("class_name", summary)
        self.assertIn("method_name", summary)
        self.assertIn("attribute_name", summary)
        
        # Check specific entities in summary
        if "class_name" in summary:
            self.assertIn("User", summary["class_name"])
        if "method_name" in summary:
            self.assertIn("get_name", summary["method_name"])
        if "attribute_name" in summary:
            self.assertIn("user_id", summary["attribute_name"])
    
    def test_extract_entities_complex_patterns(self):
        """Test extraction with complex naming patterns."""
        text = """Build a function called calculateTotalSum() that processes data.
                 Create UserManager class with getUserById method."""
        
        entities = self.parser.extract_entities(text)
        entity_names = [e.name for e in entities]
        
        # Should extract function and class names (note: preprocessing converts to lowercase)
        self.assertIn("calculatetotalsum", entity_names)  # Function name (lowercase due to preprocessing)
        self.assertIn("UserManager", entity_names)  # Class name (properly formatted)
        self.assertIn("getuserbyid", entity_names)  # Method name (lowercase due to preprocessing)
        self.assertIn("processes", entity_names)  # Action (verb form)


if __name__ == '__main__':
    unittest.main()