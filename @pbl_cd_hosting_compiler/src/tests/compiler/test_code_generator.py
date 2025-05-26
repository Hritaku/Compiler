#!/usr/bin/env python3

import os
import sys
import subprocess
from pbl_parser import parse
from pbl_code_generator import generate_code

def test_code_generator():
    """Test the code generator with various programs."""
    test_cases = [
        # Test case 1: Hello World
        ("""
println "Hello, World!"
        """, "Hello World"),
        
        # Test case 2: Variable declaration and arithmetic
        ("""
var x = 5
var y = 10
var z = x + y
println "Sum:", z
        """, "Variable arithmetic"),
        
        # Test case 3: If-else statement
        ("""
var x = 10
IF x > 5
BEGIN
    println "x is greater than 5"
END
ELSE
BEGIN
    println "x is less than or equal to 5"
END
        """, "If-else statement"),
        
        # Test case 4: Loop statement
        ("""
LOOP var i = 1, 5, 1
BEGIN
    println "Loop iteration:", i
END
        """, "Loop statement"),
        
        # Test case 5: Function declaration and call
        ("""
fn add(a, b)
BEGIN
    RETURN a + b
END

var result = add(3, 4)
println "Result:", result
        """, "Function call"),
        
        # Test case 6: Array operations
        ("""
var arr = [1, 2, 3, 4, 5]
println "Array element:", arr[2]
arr[0] = 10
println "Modified array:", arr
        """, "Array operations"),
        
        # Test case 7: Nested function calls
        ("""
fn square(x)
BEGIN
    RETURN x * x
END

fn sum_of_squares(a, b)
BEGIN
    RETURN square(a) + square(b)
END

var result = sum_of_squares(3, 4)
println "Sum of squares:", result
        """, "Nested function calls"),
        
        # Test case 8: Loop control statements
        ("""
LOOP var i = 1, 10, 1
BEGIN
    IF i == 5
    BEGIN
        MOVEOUT
    END
    println "Value:", i
END
        """, "Loop control: MOVEOUT (break)"),
        
        # Test case 9: Factorial function (recursive)
        ("""
fn factorial(n)
BEGIN
    IF n <= 1
    BEGIN
        RETURN 1
    END
    ELSE
    BEGIN
        RETURN n * factorial(n - 1)
    END
END

var result = factorial(5)
println "Factorial of 5:", result
        """, "Recursive function (factorial)"),
        
        # Test case 10: String operations
        ("""
var first_name = "John"
var last_name = "Doe"
var full_name = first_name + " " + last_name
println "Full name:", full_name
        """, "String operations"),
    ]
    
    for i, (source, description) in enumerate(test_cases):
        print(f"\n=== Test Case {i+1}: {description} ===")
        print(f"Source code:\n{source}")
        
        # Parse the source code
        ast, parse_errors = parse(source)
        
        if parse_errors:
            print("Parsing errors:")
            for error in parse_errors:
                print(f"  {error}")
            continue
        
        # Generate code
        try:
            output_file = f"test_output_{i+1}.py"
            output_path = generate_code(ast, output_file)
            print(f"Code generated successfully: {output_path}")
            
            # Display generated code
            with open(output_path, 'r') as f:
                generated_code = f.read()
            print("\nGenerated Python code (excerpt):")
            # Print only the main part of the generated code (skipping imports and runtime functions)
            code_lines = generated_code.split("\n")
            main_start = next((i for i, line in enumerate(code_lines) if line.startswith("if __name__")), -1)
            if main_start != -1:
                print("\n".join(code_lines[main_start:main_start+10]) + "\n...")
            
            # Execute the generated code
            print("\nExecution output:")
            try:
                result = subprocess.run([sys.executable, output_path], 
                                        capture_output=True, text=True, timeout=5)
                if result.returncode == 0:
                    print(result.stdout)
                else:
                    print(f"Execution failed with error:\n{result.stderr}")
            except subprocess.TimeoutExpired:
                print("Execution timed out after 5 seconds")
            except Exception as e:
                print(f"Error executing generated code: {e}")
        
        except Exception as e:
            print(f"Error during code generation: {e}")
    
    # Clean up generated files
    print("\nCleaning up generated files...")
    for i in range(1, len(test_cases) + 1):
        output_file = f"test_output_{i}.py"
        if os.path.exists(output_file):
            os.remove(output_file)
            print(f"Removed {output_file}")

if __name__ == "__main__":
    test_code_generator() 