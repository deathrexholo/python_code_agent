#!/usr/bin/env python3

try:
    print("Importing typing...")
    from typing import List, Dict, Any, Optional, Set, Type
    print("✓ typing imported")
    
    print("Importing dataclasses...")
    from dataclasses import dataclass
    print("✓ dataclasses imported")
    
    print("Importing enum...")
    from enum import Enum
    print("✓ enum imported")
    
    print("Importing models...")
    from python_code_agent.models import Parameter, FunctionSpec, ValidationResult
    print("✓ models imported")
    
    print("Importing exceptions...")
    from python_code_agent.exceptions import CodeGenerationError
    print("✓ exceptions imported")
    
    print("Importing error_handler...")
    import python_code_agent.generator.error_handler as eh
    print("✓ error_handler module imported")
    
    print("Module contents:", dir(eh))
    
    print("Trying to access ErrorHandlingGenerator...")
    if hasattr(eh, 'ErrorHandlingGenerator'):
        print("✓ ErrorHandlingGenerator found")
    else:
        print("✗ ErrorHandlingGenerator not found")
        
    print("Trying to access ParameterValidator...")
    if hasattr(eh, 'ParameterValidator'):
        print("✓ ParameterValidator found")
    else:
        print("✗ ParameterValidator not found")
        
except Exception as e:
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()