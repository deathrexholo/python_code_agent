#!/usr/bin/env python3
"""
Demonstration script for the Python Code Agent's optimization system.

This script shows how the CodeOptimizer can improve code performance,
readability, and enforce best practices.
"""

from python_code_agent.optimizer.code_optimizer import CodeOptimizer


def main():
    """Demonstrate the code optimization capabilities."""
    optimizer = CodeOptimizer()
    
    # Example 1: Performance optimization
    print("=== Performance Optimization Demo ===")
    unoptimized_code = """
def process_items(items):
    result = []
    for item in items:
        if item > 0:
            result.append(item * 2)
    return result

def nested_loop_example(matrix):
    total = 0
    for i in range(len(matrix)):
        for j in range(len(matrix[i])):
            total += matrix[i][j]
    return total
"""
    
    print("Original code:")
    print(unoptimized_code)
    
    # Analyze algorithm efficiency
    analysis = optimizer.analyze_algorithm_efficiency(unoptimized_code)
    print(f"\nAlgorithm Analysis:")
    print(f"Time Complexity: {analysis.time_complexity}")
    print(f"Space Complexity: {analysis.space_complexity}")
    print(f"Bottlenecks: {analysis.bottlenecks}")
    print(f"Optimization Opportunities: {analysis.optimization_opportunities}")
    
    # Get data structure optimization suggestions
    suggestions = optimizer.suggest_data_structure_optimizations(unoptimized_code)
    print(f"\nData Structure Suggestions:")
    for suggestion in suggestions:
        print(f"Line {suggestion.line_number}: {suggestion.message}")
    
    # Example 2: Readability improvement
    print("\n=== Readability Improvement Demo ===")
    messy_code = """
def calculate(x,y):
    if x==None:
        return None
    result=x+y*2
    return result
"""
    
    print("Original messy code:")
    print(messy_code)
    
    improved_code = optimizer.improve_readability(messy_code)
    print("Improved code:")
    print(improved_code)
    
    # Example 3: Best practices enforcement
    print("\n=== Best Practices Demo ===")
    bad_practices_code = """
def check_value(value):
    if value == None:
        return False
    if value != None and value > 0:
        return True
    return False
"""
    
    print("Code with bad practices:")
    print(bad_practices_code)
    
    best_practices_code = optimizer.apply_best_practices(bad_practices_code)
    print("Code with best practices applied:")
    print(best_practices_code)
    
    # Example 4: PEP 8 style enforcement
    print("\n=== PEP 8 Style Demo ===")
    unstylish_code = "def test(x,y):return x+y*2"
    
    print("Unstylish code:")
    print(unstylish_code)
    
    styled_code = optimizer.enforce_pep8_style(unstylish_code)
    print("PEP 8 styled code:")
    print(styled_code)


if __name__ == "__main__":
    main()