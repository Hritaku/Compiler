#!/usr/bin/env python3

from pbl_parser import parse
from pbl_semantic_analyzer import analyze

def test_semantic_analyzer():
    """Test the semantic analyzer with various programs."""
    test_cases = [
        # Test case 1: Correct program
        ("""
fn factorial(n)
BEGIN
    IF n <= 1
    BEGIN
        RETURN 1
    END
    ELSE
    BEGIN
        RETURN n * factorial(n-1)
    END
END

var num = 5
var result = factorial(num)
println "Factorial of", num, "=", result
        """, "Correct program", False),  # Shouldn't have errors
        
        # Test case 2: Undefined variable
        ("""
fn test()
BEGIN
    print x 
END

test()
        """, "Undefined variable", True),  # Should have errors
        
        # Test case 3: Duplicate variable declaration
        ("""
var x = 10
var x = 20  
        """, "Duplicate variable declaration", True),  # Should have errors
        
        # Test case 4: Duplicate function declaration
        ("""
fn test()
BEGIN
    print "Test 1"
END

fn test()  
BEGIN
    print "Test 2"
END
        """, "Duplicate function declaration", True),  # Should have errors
        
        # Test case 5: Duplicate parameter
        ("""
fn test(a, a) 
BEGIN
    print a
END
        """, "Duplicate parameter", True),  # Should have errors
        
        # Test case 6: Return outside function
        ("""
var x = 10
RETURN x  # Not inside a function
        """, "Return outside function", True),  # Should have errors
        
        # Test case 7: NEXT outside loop
        ("""
var i = 0
NEXT  # Not inside a loop
        """, "NEXT outside loop", True),  # Should have errors
        
        # Test case 8: MOVEOUT outside loop
        ("""
var i = 0
MOVEOUT  # Not inside a loop
        """, "MOVEOUT outside loop", True),  # Should have errors
        
        # Test case 9: Undefined function
        ("""
var x = nonexistentFunction()  
        """, "Undefined function", True),  # Should have errors
        
        # Test case 10: Wrong number of arguments
        ("""
fn add(a, b)
BEGIN
    RETURN a + b
END
var y = 10 > 3 * 6 
var x = add(1)  
        """, "Wrong number of arguments", True),  # Should have errors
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
        
        semantic_errors = analyze(ast)
        
        if semantic_errors:
            print("Semantic errors:")
            for error in semantic_errors:
                print(f"  {error}")
            
            # Check if we expected errors
            if should_have_errors:
                print("PASS: Expected semantic errors found")
            else:
                print("FAIL: Unexpected semantic errors")
        else:
            print("No semantic errors found")
            
            # Check if we expected no errors
            if not should_have_errors:
                print("PASS: No semantic errors, as expected")
            else:
                print("FAIL: Expected semantic errors, but none found")

if __name__ == "__main__":
    test_semantic_analyzer() 