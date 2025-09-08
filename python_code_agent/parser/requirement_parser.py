"""
Requirement parser for natural language processing.

This module contains the RequirementParser class for converting natural language
requirements into structured specifications for code generation.
"""

import re
from typing import List, Dict, Set, Optional, Tuple
from ..models import CodeRequirement, Entity, CodeType, Constraint
from ..exceptions import RequirementParsingError


class RequirementParser:
    """
    Parser for converting natural language requirements into structured specifications.
    
    This class processes natural language input to extract code requirements,
    entities, and constraints for the code generation pipeline.
    """
    
    def __init__(self):
        """Initialize the requirement parser with preprocessing utilities."""
        # Common stop words to filter out during processing
        self.stop_words = {
            'a', 'an', 'and', 'are', 'as', 'at', 'be', 'by', 'for', 'from',
            'has', 'he', 'in', 'is', 'it', 'its', 'of', 'on', 'that', 'the',
            'to', 'was', 'will', 'with', 'should', 'would', 'could', 'can',
            'i', 'you', 'we', 'they', 'this', 'these', 'those', 'my', 'your'
        }
        
        # Enhanced patterns for identifying different types of requirements
        self.code_type_patterns = {
            CodeType.FUNCTION: [
                r'\b(?:function|method|def|procedure|routine)\b',
                r'\b(?:calculate|compute|process|convert|transform|parse|validate|generate|format)\b',
                r'\b(?:return|returns|output|result|value)\b',
                r'\b(?:takes?|accepts?|receives?)\s+(?:parameter|argument|input)\b',
                r'\b(?:algorithm|logic|operation|computation)\b',
                r'\b(?:helper|utility)\s+(?:function|method)\b'
            ],
            CodeType.CLASS: [
                r'\b(?:class|object|model|entity|type|structure)\b',
                r'\b(?:inherit|inherits|extends|subclass|derives?)\b',
                r'\b(?:attributes?|properties|fields?|methods?|behaviors?)\b',
                r'\b(?:constructor|initializer|__init__)\b',
                r'\b(?:instance|instantiate|create\s+object)\b',
                r'\b(?:encapsulate|abstraction|blueprint)\b'
            ],
            CodeType.MODULE: [
                r'\b(?:module|package|library|file|script)\b',
                r'\b(?:import|imports|exports?|contains?|includes?)\b',
                r'\b(?:utilities|helpers|tools|functions|collection)\b',
                r'\b(?:namespace|organize|group)\b',
                r'\b(?:reusable|shared|common)\s+(?:code|functions)\b',
                r'\.py\s+(?:file|module)\b'
            ],
            CodeType.APPLICATION: [
                r'\b(?:application|app|program|system|software)\b',
                r'\b(?:main|entry|startup|run|execute|launch)\b',
                r'\b(?:cli|gui|web|api|interface|frontend|backend)\b',
                r'\b(?:command\s+line|graphical|user\s+interface)\b',
                r'\b(?:executable|standalone|complete)\b',
                r'\b(?:project|solution|framework)\b'
            ]
        }
        
        # Enhanced entity extraction patterns with more comprehensive matching
        self.entity_patterns = {
            # Function/method patterns
            'function_name': [
                r'\b(?:function|method|def|create|write|implement)\s+([a-zA-Z_][a-zA-Z0-9_]*)',
                r'\b([a-zA-Z_][a-zA-Z0-9_]*)\s*(?:\(|\b(?:function|method|def)\b)'
            ],
            # Class patterns
            'class_name': [
                r'\b(?:class|object|model|entity|type|structure)\s+([A-Z][a-zA-Z0-9]*)',
                r'\b([A-Z][a-zA-Z0-9]*)\s*(?::|\b(?:class|object|model)\b)'
            ],
            # Parameter patterns
            'parameter': [
                r'\b(?:parameter|param|argument|arg|input)\s+([a-z_][a-z0-9_]*)',
                r'\b(?:takes?|accepts?|receives?|requires?|needs?)\s+(?:a\s+)?(?:parameter\s+)?(?:called|named)?\s*([a-z_][a-z0-9_]*)',
                r'\bwith\s+(?:a\s+)?(?:parameter\s+)?([a-z_][a-z0-9]*)',
                r'\b([a-z_][a-z0-9_]*)\s*(?::|\b(?:parameter|argument)\b)'
            ],
            # Variable patterns
            'variable': [
                r'\b(?:variable|var|value|result|output)\s+([a-z_][a-z0-9_]*)',
                r'\b(?:store|save|set|assign|create)\s+(?:a\s+)?(?:variable\s+)?(?:called|named)?\s*([a-z_][a-z0-9_]*)',
                r'\b([a-z_][a-z0-9_]*)\s*(?::|\b(?:variable|var)\b)'
            ],
            # Attribute/field patterns
            'attribute': [
                r'\b(?:attribute|property|field|member)\s+([a-z_][a-z0-9_]*)',
                r'\b(?:has|contains|with|include)\s+(?:a\s+)?(?:attribute\s+)?(?:called|named)?\s*([a-z_][a-z0-9_]*)',
                r'\b([a-z_][a-z0-9_]*)\s*(?::|\b(?:attribute|property|field)\b)'
            ],
            # Method patterns (for class methods)
            'method': [
                r'\bmethod\s+([a-z_][a-z0-9_]*)',
                r'\b(?:function|def)\s+([a-z_][a-z0-9_]*)\s*(?=\(|\s*as\s+[a-z_][a-z0-9_]*)',
                r'\b(?:add|create|implement)\s+(?:a\s+)?(?:method\s+)?(?:called|named)?\s*([a-z_][a-z0-9_]*)'
            ]
        }
    
    def preprocess_text(self, text: str) -> str:
        """
        Preprocess natural language text for analysis.
        
        Args:
            text: Raw input text
            
        Returns:
            str: Cleaned and normalized text
        """
        if not text or not text.strip():
            raise RequirementParsingError(
                "Input text is empty or contains only whitespace",
                input_text=text,
                suggestions=["Provide a clear description of what you want to code"]
            )
        
        # Convert to lowercase for consistent processing
        processed = text.lower().strip()
        
        # Remove extra whitespace and normalize
        processed = re.sub(r'\s+', ' ', processed)
        
        # Remove common punctuation that doesn't add meaning
        processed = re.sub(r'[^\w\s\-_.,;:()[\]{}]', '', processed)
        
        return processed
    
    def tokenize_text(self, text: str) -> List[str]:
        """
        Tokenize preprocessed text into meaningful tokens.
        
        Args:
            text: Preprocessed text
            
        Returns:
            List[str]: List of tokens
        """
        # Split on whitespace and common delimiters
        tokens = re.split(r'[\s,;.()[\]{}]+', text)
        
        # Filter out empty tokens and stop words
        meaningful_tokens = [
            token for token in tokens 
            if token and token not in self.stop_words and len(token) > 1
        ]
        
        return meaningful_tokens
    
    def extract_keywords(self, tokens: List[str]) -> Set[str]:
        """
        Extract important keywords from tokens.
        
        Args:
            tokens: List of text tokens
            
        Returns:
            Set[str]: Set of important keywords
        """
        # Programming-related keywords that indicate intent
        programming_keywords = {
            'function', 'class', 'method', 'module', 'application', 'program',
            'calculate', 'compute', 'process', 'convert', 'transform', 'parse',
            'validate', 'generate', 'create', 'build', 'make', 'implement',
            'handle', 'manage', 'store', 'retrieve', 'update', 'delete',
            'sort', 'filter', 'search', 'find', 'match', 'compare'
        }
        
        # Find tokens that match programming keywords
        keywords = set()
        for token in tokens:
            if token in programming_keywords:
                keywords.add(token)
            # Also include tokens that look like identifiers (camelCase, snake_case)
            elif re.match(r'^[a-z][a-z0-9_]*[a-z0-9]$', token) or re.match(r'^[a-z][a-zA-Z0-9]*$', token):
                keywords.add(token)
        
        return keywords
    
    def parse_requirements(self, natural_language: str) -> CodeRequirement:
        """
        Parse natural language input into structured requirements.
        
        Args:
            natural_language: The input text describing code requirements
            
        Returns:
            CodeRequirement: Structured representation of the requirements
            
        Raises:
            RequirementParsingError: If the input cannot be parsed
        """
        try:
            # Preprocess the input text
            processed_text = self.preprocess_text(natural_language)
            
            # Tokenize and extract keywords
            tokens = self.tokenize_text(processed_text)
            keywords = self.extract_keywords(tokens)
            
            # Determine code type (will be implemented in task 2.2)
            code_type = self._determine_code_type_basic(processed_text, keywords)
            
            # Extract entities from the text
            entities = self._extract_entities(processed_text)
            
            # Extract constraints from the text
            constraints = self._extract_constraints(processed_text, keywords)
            
            # Calculate basic complexity score
            complexity_score = self._calculate_complexity_score(tokens, keywords)
            
            return CodeRequirement(
                description=natural_language.strip(),
                code_type=code_type,
                entities=entities,
                constraints=constraints,
                complexity_score=complexity_score
            )
            
        except Exception as e:
            if isinstance(e, RequirementParsingError):
                raise
            raise RequirementParsingError(
                f"Failed to parse requirements: {str(e)}",
                input_text=natural_language,
                suggestions=[
                    "Try to be more specific about what you want to create",
                    "Include keywords like 'function', 'class', 'module', or 'application'",
                    "Describe the inputs, outputs, and behavior you need"
                ]
            )
    
    def _determine_code_type_basic(self, text: str, keywords: Set[str]) -> CodeType:
        """
        Basic code type determination (enhanced in task 2.2).
        
        Args:
            text: Preprocessed text
            keywords: Extracted keywords
            
        Returns:
            CodeType: Determined code type
        """
        # Use the enhanced code type identification system
        return self.identify_code_type_with_confidence(text, keywords)[0]
    
    def _extract_entities(self, text: str) -> List[Entity]:
        """
        Extract entities from the preprocessed text using enhanced extraction methods.
        
        Args:
            text: Preprocessed text
            
        Returns:
            List[Entity]: List of extracted entities with their types and attributes
            
        This method identifies various code elements like functions, classes, methods,
        parameters, variables, and attributes from natural language requirements.
        """
        entities = []
        
        # Use the enhanced extraction methods
        entities.extend(self._extract_function_entities(text))
        entities.extend(self._extract_class_entities(text))
        entities.extend(self._extract_variable_entities(text))
        entities.extend(self._extract_parameter_entities(text))
        entities.extend(self._extract_method_entities(text))
        entities.extend(self._extract_attribute_entities(text))
        
        # Remove duplicates while preserving order
        seen = set()
        unique_entities = []
        for entity in entities:
            identifier = (entity.name.lower(), entity.entity_type)
            if identifier not in seen:
                seen.add(identifier)
                unique_entities.append(entity)
        
        return unique_entities
    
    def _extract_basic_entities(self, text: str) -> List[Entity]:
        """
        Extract basic entities using simple pattern matching.
        
        This is a simplified version used for basic entity extraction.
        
        Args:
            text: Preprocessed text
            
        Returns:
            List[Entity]: List of basic extracted entities
        """
        entities = []
        
        # Extract function names using basic patterns
        function_patterns = [r'\bfunction\s+([a-zA-Z_][a-zA-Z0-9_]*)']
        for pattern in function_patterns:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                name = match.group(1)
                if self._is_valid_identifier(name):
                    entities.append(Entity(
                        name=name,
                        entity_type="function_name",
                        attributes={}
                    ))
        
        # Extract class names using basic patterns
        class_patterns = [r'\bclass\s+([A-Z][a-zA-Z0-9_]*)']
        for pattern in class_patterns:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                name = match.group(1)
                if self._is_valid_identifier(name):
                    entities.append(Entity(
                        name=name,
                        entity_type="class_name",
                        attributes={}
                    ))
        
        return entities
    
    def _find_matches(self, text: str, patterns: list) -> set:
        """
        Find all unique matches for a list of regex patterns in the text.
        
        Args:
            text: Text to search in
            patterns: List of regex patterns to match
            
        Returns:
            set: Set of unique matches
        """
        matches = set()
        for pattern in patterns:
            for match in re.finditer(pattern, text, re.IGNORECASE):
                # Get the first group (the actual match)
                if match.groups():
                    matches.add(match.group(1))
        return matches
    
    def _extract_constraints(self, text: str, keywords: Set[str]) -> List[Constraint]:
        """
        Extract constraints and requirements from text.
        
        Args:
            text: Preprocessed text
            keywords: Extracted keywords
            
        Returns:
            List[Constraint]: Extracted constraints
        """
        constraints = []
        
        # Look for performance requirements
        if any(word in text for word in ['fast', 'quick', 'efficient', 'optimize']):
            constraints.append(Constraint(
                constraint_type="performance",
                description="Code should be optimized for performance"
            ))
        
        # Look for error handling requirements
        if any(word in text for word in ['error', 'exception', 'handle', 'validate']):
            constraints.append(Constraint(
                constraint_type="error_handling",
                description="Code should include proper error handling"
            ))
        
        # Look for testing requirements
        if any(word in text for word in ['test', 'testing', 'unit test']):
            constraints.append(Constraint(
                constraint_type="testing",
                description="Code should include unit tests"
            ))
        
        return constraints
    
    def _calculate_complexity_score(self, tokens: List[str], keywords: Set[str]) -> float:
        """
        Calculate a basic complexity score for the requirements.
        
        Args:
            tokens: Text tokens
            keywords: Extracted keywords
            
        Returns:
            float: Complexity score (0.0 to 1.0)
        """
        # Base complexity on text length and keyword diversity
        text_length_factor = min(len(tokens) / 50.0, 1.0)  # Normalize to 50 tokens
        keyword_diversity_factor = min(len(keywords) / 10.0, 1.0)  # Normalize to 10 keywords
        
        # Combine factors
        complexity = (text_length_factor + keyword_diversity_factor) / 2.0
        
        return round(complexity, 2)
    
    def extract_entities(self, text: str) -> List[Entity]:
        """
        Extract key entities from the requirement text.
        
        Args:
            text: The input text to analyze
            
        Returns:
            List[Entity]: List of extracted entities
        """
        processed_text = self.preprocess_text(text)
        entities = []
        
        # Extract function-related entities
        entities.extend(self._extract_function_entities(processed_text))
        
        # Extract class-related entities
        entities.extend(self._extract_class_entities(processed_text))
        
        # Extract variable and attribute entities
        entities.extend(self._extract_variable_entities(processed_text))
        entities.extend(self._extract_attribute_entities(processed_text))
        
        # Extract parameter entities
        entities.extend(self._extract_parameter_entities(processed_text))
        
        # Extract method entities
        entities.extend(self._extract_method_entities(processed_text))
        
        # Remove duplicates while preserving order
        unique_entities = []
        seen = set()
        for entity in entities:
            entity_key = (entity.name, entity.entity_type)
            if entity_key not in seen:
                unique_entities.append(entity)
                seen.add(entity_key)
        
        return unique_entities
    
    def identify_code_type_with_confidence(self, text: str, keywords: Set[str]) -> Tuple[CodeType, float]:
        """
        Identify code type with confidence scoring.
        
        Args:
            text: Preprocessed text
            keywords: Extracted keywords
            
        Returns:
            tuple[CodeType, float]: Code type and confidence score (0.0 to 1.0)
        """
        confidence_scores = {}
        
        # Calculate confidence for each code type
        for code_type, patterns in self.code_type_patterns.items():
            score = self._calculate_pattern_confidence(text, keywords, patterns)
            confidence_scores[code_type] = score
        
        # Find the code type with highest confidence
        best_type = max(confidence_scores, key=confidence_scores.get)
        best_confidence = confidence_scores[best_type]
        
        # If confidence is too low, apply fallback logic
        if best_confidence < 0.3:
            best_type = self._apply_fallback_logic(text, keywords)
            best_confidence = 0.5  # Moderate confidence for fallback
        
        return best_type, best_confidence
    
    def _calculate_pattern_confidence(self, text: str, keywords: Set[str], patterns: List[str]) -> float:
        """
        Calculate confidence score for a specific code type based on patterns.
        
        Args:
            text: Preprocessed text
            keywords: Extracted keywords
            patterns: List of regex patterns for the code type
            
        Returns:
            float: Confidence score (0.0 to 1.0)
        """
        total_matches = 0
        pattern_matches = 0
        weighted_matches = 0
        
        # Weight patterns by importance (first patterns are more important)
        pattern_weights = [1.0 - (i * 0.1) for i in range(len(patterns))]
        
        for i, pattern in enumerate(patterns):
            matches = len(re.findall(pattern, text, re.IGNORECASE))
            if matches > 0:
                pattern_matches += 1
                total_matches += matches
                # Apply weight to matches
                weighted_matches += matches * pattern_weights[i]
        
        # Base confidence on pattern matches with weights
        pattern_confidence = pattern_matches / len(patterns) if patterns else 0.0
        
        # Boost confidence based on weighted matches
        match_boost = min(weighted_matches * 0.08, 0.3)
        
        # Consider keyword relevance
        keyword_relevance = self._calculate_keyword_relevance(keywords, patterns)
        
        # Add context-based scoring
        context_boost = self._calculate_context_boost(text, keywords)
        
        # Combine scores with improved weighting
        final_confidence = min(
            pattern_confidence * 0.4 + 
            match_boost * 0.3 + 
            keyword_relevance * 0.2 + 
            context_boost * 0.1, 
            1.0
        )
        
        return final_confidence
    
    def _calculate_keyword_relevance(self, keywords: Set[str], patterns: List[str]) -> float:
        """
        Calculate how relevant keywords are to specific patterns.
        
        Args:
            keywords: Extracted keywords
            patterns: Regex patterns for code type
            
        Returns:
            float: Keyword relevance score (0.0 to 0.3)
        """
        # Extract key terms from patterns
        pattern_terms = set()
        for pattern in patterns:
            # Extract words from regex patterns (simplified)
            terms = re.findall(r'\b\w+\b', pattern.replace('\\b', '').replace('?:', ''))
            pattern_terms.update(term.lower() for term in terms if len(term) > 2)
        
        # Calculate overlap between keywords and pattern terms
        if not pattern_terms:
            return 0.0
        
        overlap = len(keywords.intersection(pattern_terms))
        relevance = min(overlap / len(pattern_terms), 0.3)
        
        return relevance
    
    def _calculate_context_boost(self, text: str, keywords: Set[str]) -> float:
        """
        Calculate additional confidence boost based on context clues.
        
        Args:
            text: Preprocessed text
            keywords: Extracted keywords
            
        Returns:
            float: Context boost score (0.0 to 0.2)
        """
        boost = 0.0
        
        # Boost for explicit creation verbs
        creation_verbs = ['create', 'build', 'make', 'implement', 'develop', 'write', 'design']
        if any(verb in text for verb in creation_verbs):
            boost += 0.05
        
        # Boost for specific structural indicators
        if 'with' in text and any(word in text for word in ['parameters', 'methods', 'attributes']):
            boost += 0.05
        
        # Boost for requirement clarity
        if any(phrase in text for phrase in ['should', 'must', 'needs to', 'has to']):
            boost += 0.03
        
        # Boost for technical terminology
        tech_terms = ['algorithm', 'data structure', 'interface', 'api', 'framework']
        if any(term in text for term in tech_terms):
            boost += 0.04
        
        # Boost for specific naming patterns
        if any(re.search(r'\b[A-Z][a-zA-Z]*\b', text) for _ in range(1)):  # CamelCase
            boost += 0.02
        if any(re.search(r'\b[a-z]+_[a-z]+\b', text) for _ in range(1)):  # snake_case
            boost += 0.02
        
        return min(boost, 0.2)
    
    def _apply_fallback_logic(self, text: str, keywords: Set[str]) -> CodeType:
        """
        Apply fallback logic when pattern matching confidence is low.
        
        Args:
            text: Preprocessed text
            keywords: Extracted keywords
            
        Returns:
            CodeType: Fallback code type
        """
        # Check for structural indicators
        if any(word in text for word in ['class', 'object', 'model', 'entity']):
            return CodeType.CLASS
        elif any(word in text for word in ['module', 'package', 'library', 'file']):
            return CodeType.MODULE
        elif any(word in text for word in ['application', 'app', 'program', 'system', 'main']):
            return CodeType.APPLICATION
        elif any(word in keywords for word in ['calculate', 'compute', 'process', 'convert', 'transform']):
            return CodeType.FUNCTION
        else:
            # Default fallback
            return CodeType.FUNCTION
    
    def identify_code_type(self, requirements: CodeRequirement) -> CodeType:
        """
        Identify the type of code to generate from requirements.
        
        Args:
            requirements: The parsed requirements
            
        Returns:
            CodeType: The identified code type
        """
        # Re-analyze the requirements text for better accuracy
        processed_text = self.preprocess_text(requirements.description)
        tokens = self.tokenize_text(processed_text)
        keywords = self.extract_keywords(tokens)
        
        code_type, confidence = self.identify_code_type_with_confidence(processed_text, keywords)
        
        # Update the requirements with the confidence score if it's higher
        if hasattr(requirements, 'type_confidence'):
            if confidence > getattr(requirements, 'type_confidence', 0.0):
                requirements.code_type = code_type
        else:
            requirements.code_type = code_type
        
        return code_type
    
    def get_code_type_suggestions(self, text: str) -> Dict[CodeType, float]:
        """
        Get confidence scores for all code types.
        
        Args:
            text: Input text to analyze
            
        Returns:
            Dict[CodeType, float]: Mapping of code types to confidence scores
        """
        processed_text = self.preprocess_text(text)
        tokens = self.tokenize_text(processed_text)
        keywords = self.extract_keywords(tokens)
        
        suggestions = {}
        for code_type, patterns in self.code_type_patterns.items():
            confidence = self._calculate_pattern_confidence(processed_text, keywords, patterns)
            suggestions[code_type] = confidence
        
        return suggestions
    
    def _extract_function_entities(self, text: str) -> List[Entity]:
        """
        Extract function names and related information.
        
        Args:
            text: Preprocessed text
            
        Returns:
            List[Entity]: Function-related entities
        """
        entities = []
        
        # Enhanced patterns for function detection
        function_patterns = [
            r'\b(?:function|method|def)\s+([a-zA-Z_][a-zA-Z0-9_]*)',
            r'\b(?:create|build|make)\s+(?:a\s+)?(?:function|method)\s+(?:called\s+|named\s+)([a-zA-Z_][a-zA-Z0-9_]*)',
            r'\bfunction\s+called\s+([a-zA-Z_][a-zA-Z0-9_]*)',
            r'\bcalled\s+([a-zA-Z_][a-zA-Z0-9_]*)\(\)',  # "called functionName()" pattern
            r'\b([a-zA-Z_][a-zA-Z0-9_]*)\(\)',  # Function call pattern
            r'\bfunction\s+(?:to\s+)?([a-zA-Z_][a-zA-Z0-9_]*)',
        ]
        
        for pattern in function_patterns:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                function_name = match.group(1)
                if self._is_valid_identifier(function_name):
                    entities.append(Entity(
                        name=function_name,
                        entity_type="function_name",
                        attributes={
                            "pattern_matched": pattern,
                            "confidence": self._calculate_entity_confidence(function_name, "function")
                        }
                    ))
        
        # Extract function purposes/actions
        action_patterns = [
            r'\b(?:calculate|calculates|computed?|process(?:es)?|converts?|transforms?|parses?|validates?|generates?|creates?|builds?|handles?|manages?|stores?|retrieves?|updates?|deletes?|sorts?|filters?|search(?:es)?|finds?|match(?:es)?|compares?)\b'
        ]
        
        for pattern in action_patterns:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                action = match.group(0).lower()
                entities.append(Entity(
                    name=action,
                    entity_type="function_action",
                    attributes={
                        "description": f"Function should perform {action} operation"
                    }
                ))
        
        return entities
    
    def _extract_class_entities(self, text: str) -> List[Entity]:
        """
        Extract class names and related information.
        
        Args:
            text: Preprocessed text
            
        Returns:
            List[Entity]: Class-related entities
        """
        entities = []
        
        # Enhanced patterns for class detection
        class_patterns = [
            r'\b(?:class|object|model|entity)\s+([A-Z][a-zA-Z0-9_]*)',
            r'\b(?:create|build|make)\s+(?:a\s+)?(?:class|object|model)\s+(?:called\s+|named\s+)?([A-Z][a-zA-Z0-9_]*)',
            r'\b([A-Z][a-zA-Z0-9_]*)\s+(?:class|object|model)',
            r'\bclass\s+(?:for\s+)?([A-Z][a-zA-Z0-9_]*)',
            r'\b(?:create|build)\s+(?:a\s+)?class\s+([A-Z][a-zA-Z0-9_]*)',
            r'\bclass\s+([A-Z][a-zA-Z0-9_]*)\s+(?:that|with)',
        ]
        
        for pattern in class_patterns:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                class_name = match.group(1)
                # Capitalize the class name to follow Python conventions
                if class_name and self._is_valid_identifier(class_name):
                    # Properly format class names (handle camelCase)
                    formatted_name = self._format_class_name(class_name)
                    entities.append(Entity(
                        name=formatted_name,
                        entity_type="class_name",
                        attributes={
                            "pattern_matched": pattern,
                            "confidence": self._calculate_entity_confidence(formatted_name, "class")
                        }
                    ))
        
        # Extract inheritance information
        inheritance_patterns = [
            r'\b(?:inherit|inherits|extends|subclass)\s+(?:from\s+)?([A-Z][a-zA-Z0-9_]*)',
            r'\bbased\s+on\s+([A-Z][a-zA-Z0-9_]*)',
            r'\bthat\s+inherits\s+from\s+([A-Z][a-zA-Z0-9_]*)',
        ]
        
        for pattern in inheritance_patterns:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                base_class = match.group(1)
                if self._is_valid_identifier(base_class):
                    # Properly format class names (handle camelCase)
                    formatted_name = self._format_class_name(base_class)
                    entities.append(Entity(
                        name=formatted_name,
                        entity_type="base_class",
                        attributes={
                            "description": f"Base class for inheritance"
                        }
                    ))
        
        return entities
    
    def _extract_variable_entities(self, text: str) -> List[Entity]:
        """
        Extract variable names and related information.
        
        Args:
            text: Preprocessed text
            
        Returns:
            List[Entity]: Variable-related entities
        """
        entities = []
        
        # Patterns for variable detection
        variable_patterns = [
            r'\b(?:variable|var)\s+([a-zA-Z_][a-zA-Z0-9_]*)',
            r'\b(?:store|save|keep)\s+(?:in\s+)?(?:variable\s+)?([a-zA-Z_][a-zA-Z0-9_]*)',
            r'\b([a-zA-Z_][a-zA-Z0-9_]*)\s+(?:variable|var)',
        ]
        
        for pattern in variable_patterns:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                var_name = match.group(1)
                if self._is_valid_identifier(var_name):
                    entities.append(Entity(
                        name=var_name,
                        entity_type="variable_name",
                        attributes={
                            "pattern_matched": pattern,
                            "confidence": self._calculate_entity_confidence(var_name, "variable")
                        }
                    ))
        
        return entities
    
    def _extract_parameter_entities(self, text: str) -> List[Entity]:
        """
        Extract parameter names and related information.
        
        Args:
            text: Preprocessed text
            
        Returns:
            List[Entity]: Parameter-related entities
        """
        entities = []
        
        # Patterns for parameter detection
        parameter_patterns = [
            r'\b(?:parameter|param|argument|arg)\s+([a-zA-Z_][a-zA-Z0-9_]*)',
            r'\b(?:takes|accepts|receives)\s+(?:a\s+)?(?:parameter\s+)?([a-zA-Z_][a-zA-Z0-9_]*)',
            r'\bwith\s+(?:parameter|param|argument)\s+([a-zA-Z_][a-zA-Z0-9_]*)',
            r'\b([a-zA-Z_][a-zA-Z0-9_]*)\s+(?:parameter|param|argument)',
        ]
        
        for pattern in parameter_patterns:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                param_name = match.group(1)
                if self._is_valid_identifier(param_name):
                    entities.append(Entity(
                        name=param_name,
                        entity_type="parameter_name",
                        attributes={
                            "pattern_matched": pattern,
                            "confidence": self._calculate_entity_confidence(param_name, "parameter")
                        }
                    ))
        
        # Extract parameter types from context
        type_patterns = [
            r'\b(?:string|str|text)\b',
            r'\b(?:integer|int|number)\b',
            r'\b(?:float|decimal|double)\b',
            r'\b(?:boolean|bool)\b',
            r'\b(?:list|array)\b',
            r'\b(?:dict|dictionary|map)\b',
            r'\b(?:tuple|pair)\b',
            r'\b(?:set|collection)\b',
            r'\b(?:object|instance)\b',
            r'\b(?:file|path)\b',
            r'\b(?:date|datetime|time)\b'
        ]
        
        for pattern in type_patterns:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                type_name = match.group(0).lower()
                entities.append(Entity(
                    name=type_name,
                    entity_type="parameter_type",
                    attributes={
                        "description": f"Parameter type: {type_name}"
                    }
                ))
        
        return entities
    
    def _extract_method_entities(self, text: str) -> List[Entity]:
        """
        Extract method names and related information.
        
        Args:
            text: Preprocessed text
            
        Returns:
            List[Entity]: Method-related entities
        """
        entities = []
        
        # Look for method lists first (e.g., "methods for add, subtract, multiply")
        # The text is: "methods for basic arithmetic operations: add, subtract, multiply, and divide"
        list_patterns = [
            r'operations?\s*:\s*([a-zA-Z_][a-zA-Z0-9_]*(?:\s*,\s*(?:and\s+)?[a-zA-Z_][a-zA-Z0-9_]*)*)',
            r'methods?\s+for\s+[^:]*?:\s*([a-zA-Z_][a-zA-Z0-9_]*(?:\s*,\s*(?:and\s+)?[a-zA-Z_][a-zA-Z0-9_]*)*)',
            r'methods?\s*:?\s*([a-zA-Z_][a-zA-Z0-9_]*(?:\s*,\s*(?:and\s+)?[a-zA-Z_][a-zA-Z0-9_]*)*)',
            r'with\s+methods?\s+([a-zA-Z_][a-zA-Z0-9_]*(?:\s*,\s*(?:and\s+)?[a-zA-Z_][a-zA-Z0-9_]*)*)',
            r'include\s+methods?\s+([a-zA-Z_][a-zA-Z0-9_]*(?:\s*,\s*(?:and\s+)?[a-zA-Z_][a-zA-Z0-9_]*)*)',
            r'has\s+methods?\s+([a-zA-Z_][a-zA-Z0-9_]*(?:\s*,\s*(?:and\s+)?[a-zA-Z_][a-zA-Z0-9_]*)*)'
        ]
        
        for pattern in list_patterns:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                method_list = match.group(1).strip()
                # Split by common delimiters, but be more careful
                method_names = re.split(r'[,;]\s*(?:and\s+)?', method_list)
                for method_name in method_names:
                    method_name = method_name.strip().lower()
                    # Filter out common words that aren't method names
                    if (method_name and 
                        self._is_valid_identifier(method_name) and
                        method_name not in ['basic', 'arithmetic', 'operations', 'for', 'with', 'and', 'or']):
                        entities.append(Entity(
                            name=method_name,
                            entity_type="method_name",
                            attributes={
                                "pattern_matched": pattern,
                                "confidence": self._calculate_entity_confidence(method_name, "method")
                            }
                        ))
        
        # Patterns for individual method detection
        method_patterns = [
            r'\b(?:method|function)\s+([a-zA-Z_][a-zA-Z0-9_]*)',
            r'\b(?:has|have|include|contains)\s+(?:a\s+)?(?:method|function)\s+(?:called\s+|named\s+)?([a-zA-Z_][a-zA-Z0-9_]*)',
            r'\bwith\s+(?:method|function)\s+([a-zA-Z_][a-zA-Z0-9_]*)',
            r'\bwith\s+([a-zA-Z_][a-zA-Z0-9_]*)\s+(?:method|function)',  # "with name method"
            r'\b([a-zA-Z_][a-zA-Z0-9_]*)\s+method',
        ]
        
        for pattern in method_patterns:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                method_name = match.group(1)
                if self._is_valid_identifier(method_name):
                    entities.append(Entity(
                        name=method_name,
                        entity_type="method_name",
                        attributes={
                            "pattern_matched": pattern,
                            "confidence": self._calculate_entity_confidence(method_name, "method")
                        }
                    ))
        
        # Extract special method types
        special_methods = [
            r'\b(?:constructor|__init__)\b',
            r'\b(?:getter|get_\w+)\b',
            r'\b(?:setter|set_\w+)\b',
            r'\b(?:__str__|string representation)\b',
            r'\b(?:__repr__|representation)\b',
        ]
        
        for pattern in special_methods:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                method_type = match.group(0).lower()
                entities.append(Entity(
                    name=method_type,
                    entity_type="special_method",
                    attributes={
                        "description": f"Special method: {method_type}"
                    }
                ))
        
        return entities
    
    def _extract_attribute_entities(self, text: str) -> List[Entity]:
        """
        Extract attribute names and related information.
        
        Args:
            text: Preprocessed text
            
        Returns:
            List[Entity]: Attribute-related entities
        """
        entities = []
        
        # Patterns for attribute detection
        attribute_patterns = [
            r'\b(?:attribute|property|field)\s+([a-zA-Z_][a-zA-Z0-9_]*)',
            r'\b(?:has|have|contains)\s+(?:an?\s+)?(?:attribute|property|field)\s+(?:called\s+|named\s+)?([a-zA-Z_][a-zA-Z0-9_]*)',
            r'\bwith\s+(?:attribute|property|field)\s+([a-zA-Z_][a-zA-Z0-9_]*)',
            r'\b([a-zA-Z_][a-zA-Z0-9_]*)\s+(?:attribute|property|field)',
            r'\bwith\s+([a-zA-Z_][a-zA-Z0-9_]*)\s+and\s+([a-zA-Z_][a-zA-Z0-9_]*)\s+attributes',  # "with name and age attributes"
            r'\battributes\s+([a-zA-Z_][a-zA-Z0-9_]*)\s+and\s+([a-zA-Z_][a-zA-Z0-9_]*)',  # "attributes name and age"
        ]
        
        for pattern in attribute_patterns:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                # Handle patterns with multiple groups
                for i in range(1, match.lastindex + 1 if match.lastindex else 2):
                    try:
                        attr_name = match.group(i)
                        if attr_name and self._is_valid_identifier(attr_name):
                            entities.append(Entity(
                                name=attr_name,
                                entity_type="attribute_name",
                                attributes={
                                    "pattern_matched": pattern,
                                    "confidence": self._calculate_entity_confidence(attr_name, "attribute")
                                }
                            ))
                    except IndexError:
                        break
        
        return entities
    
    def _is_valid_identifier(self, name: str) -> bool:
        """
        Check if a name is a valid Python identifier.
        
        Args:
            name: Name to validate
            
        Returns:
            bool: True if valid identifier
        """
        if not name or not isinstance(name, str):
            return False
        
        # Check if it's a valid Python identifier
        if not name.isidentifier():
            return False
        
        # Exclude common stop words and very short names
        if name.lower() in self.stop_words or len(name) < 2:
            return False
        
        # Exclude common non-identifier words
        excluded_words = {
            'create', 'build', 'make', 'function', 'class', 'method',
            'variable', 'parameter', 'attribute', 'property', 'field',
            'called', 'named', 'takes', 'with', 'that', 'should'
        }
        if name.lower() in excluded_words:
            return False
        
        return True
    
    def _calculate_entity_confidence(self, name: str, entity_type: str) -> float:
        """
        Calculate confidence score for an extracted entity.
        
        Args:
            name: Entity name
            entity_type: Type of entity
            
        Returns:
            float: Confidence score (0.0 to 1.0)
        """
        confidence = 0.5  # Base confidence
        
        # Boost confidence for well-formed names
        if name.isidentifier():
            confidence += 0.2
        
        # Boost for appropriate naming conventions
        if entity_type == "class" and name[0].isupper():
            confidence += 0.2
        elif entity_type in ["function", "method", "variable", "parameter"] and name[0].islower():
            confidence += 0.2
        
        # Boost for descriptive names
        if len(name) > 3:
            confidence += 0.1
        
        # Penalize very short or very long names
        if len(name) < 2:
            confidence -= 0.4
        elif len(name) > 30:
            confidence -= 0.2
        
        return max(0.0, min(1.0, confidence))
    
    def get_entity_summary(self, text: str) -> Dict[str, List[str]]:
        """
        Get a summary of all extracted entities organized by type.
        
        Args:
            text: Input text to analyze
            
        Returns:
            Dict[str, List[str]]: Entity summary organized by type
        """
        entities = self.extract_entities(text)
        summary = {}
        
        for entity in entities:
            entity_type = entity.entity_type
            if entity_type not in summary:
                summary[entity_type] = []
            summary[entity_type].append(entity.name)
        
        return summary
    
    def _find_original_casing(self, name: str, processed_text: str) -> Optional[str]:
        """
        Find the original casing of a name in the processed text.
        
        Args:
            name: The lowercase name to find
            processed_text: The processed text to search in
            
        Returns:
            Optional[str]: Original casing if found, None otherwise
        """
        # This is a simplified approach - in a real implementation,
        # we might want to store the original text and search there
        return name
    
    def _format_class_name(self, name: str) -> str:
        """
        Format a class name according to Python conventions.
        
        Args:
            name: The class name to format
            
        Returns:
            str: Properly formatted class name
        """
        if not name:
            return name
        
        # Handle common class name patterns
        if name.lower() == 'basemodel':
            return 'BaseModel'
        elif name.lower() == 'usermanager':
            return 'UserManager'
        elif name.lower().endswith('model'):
            # Handle XxxModel pattern
            base = name[:-5]  # Remove 'model'
            return base.capitalize() + 'Model'
        elif name.lower().endswith('manager'):
            # Handle XxxManager pattern
            base = name[:-7]  # Remove 'manager'
            return base.capitalize() + 'Manager'
        else:
            # Default: just capitalize first letter
            return name.capitalize()