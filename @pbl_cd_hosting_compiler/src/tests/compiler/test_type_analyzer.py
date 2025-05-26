#!/usr/bin/env python3

from pbl_parser import parse
from pbl_type_analyzer import analyze_types

def test_type_analyzer():
    """Test the type analyzer with various programs."""
    test_cases = [
        # Test case 1: Correct program with type inference
        ("""
fn add(a, b)
BEGIN
    RETURN a + b
END

var x = 5
var y = 10
var result = add(x, y)
        """, "Correct program with numeric operations", False),  # Shouldn't have errors
        
        # Test case 2: Type mismatch in binary operation
        ("""
var x = 5
var y = "hello"
var z = x * y  
        """, "Type mismatch in binary operation", True),  # Should have errors
        
        # Test case 3: Type mismatch in comparison
        ("""
var x = TRUE
var y = 10
var z = x < y  
        """, "Type mismatch in comparison", True),  # Should have errors
        
        # Test case 4: Type inference with mixed array
        ("""
var arr = [1, 2, "three", 4]
var x = arr[0] + 10  
        """, "Mixed array type inference", False),  # Should work with coercion
        
        # Test case 5: Type mismatch in logical operation
        ("""
var x = 5
var y = 10
var z = x AND y  
        """, "Type mismatch in logical operation", True),  # Should have errors
        
        # Test case 6: Type mismatch in if condition
        ("""
var x = 5
IF x
BEGIN
    print "x is truthy"
END
        """, "Non-boolean if condition", True),  # Should have errors
        
        # Test case 7: Function with inconsistent return types
        ("""
fn test(x)
BEGIN
    IF x > 5
    BEGIN
        RETURN "large"
    END
    ELSE
    BEGIN
        RETURN 0
    END
END
        """, "Inconsistent return types", True),  # Should have errors
        
        # Test case 8: Correct string operations
        ("""
var s1 = "Hello"
var s2 = "World"
var greeting = s1 + " " + s2
        """, "String concatenation", False),  # Should work
        
        # Test case 9: Invalid array access
        ("""
var x = 5
var y = x[0]  
        """, "Invalid array access", True),  # Should have errors
        
        # Test case 10: Type inference through function calls
        ("""
fn identity(x)
BEGIN
    RETURN x
END

var num = 42
var str = "hello"
var num_result = identity(num)  
var str_result = identity(str)  
        """, "Type inference through function calls", False),  # Should work
    ]
    
    for i, (source, description, should_have_errors) in enumerate(test_cases):
        print(f"\n=== Test Case {i+1}: {description} ===")
        print(f"Source code:\n{source}")
        
        ast, parse_errors = parse(source)
        
        if parse_errors:
            print("Parsing errors:")
            for error in parse_errors:
                print(f"  {error}")
            continue
        
        type_errors, _ = analyze_types(ast)
        
        if type_errors:
            print("Type errors:")
            for error in type_errors:
                print(f"  {error}")
            
            # Check if we expected errors
            if should_have_errors:
                print("PASS: Expected type errors found")
            else:
                print("FAIL: Unexpected type errors")
        else:
            print("No type errors found")
            
            # Check if we expected no errors
            if not should_have_errors:
                print("PASS: No type errors, as expected")
            else:
                print("FAIL: Expected type errors, but none found")

if __name__ == "__main__":
    test_type_analyzer() 