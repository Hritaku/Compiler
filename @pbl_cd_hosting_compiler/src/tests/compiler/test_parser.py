#!/usr/bin/env python3

from pbl_parser import parse, Program, FunctionDeclaration, VariableDeclaration, IfStatement, LoopStatement

def test_parser():
    """Test the parser with various code examples."""
    test_cases = [
        # Test case 1: Variable declarations
        ("""
var x
var y = 10
var s = "hello"
var flag = TRUE
        """, "Variable declarations"),
        
        # Test case 2: Function declaration
        ("""
fn add(a, b)
BEGIN
    RETURN a + b
END
        """, "Function declaration"),
        
        # Test case 3: Conditional statements
        ("""
IF x > 0
BEGIN
    print "Positive"
END
ELSE IF x == 0
BEGIN
    print "Zero"
END
ELSE
BEGIN
    print "Negative"
END
        """, "Conditional statements"),
        
        # Test case 4: Loops
        ("""
LOOP var i = 0, 10, 2
BEGIN
    print i
END
        """, "Loop statement"),
        
        # Test case 5: Comments and print statements
        ("""
COMMENT This is a comment
print "Hello, world!"
println "Hello with newline"
        """, "Comments and print statements"),
        
        # Test case 6: Arrays
        ("""
var arr = [1, 2, 3]
var x = arr[0]
arr[1] = 42
        """, "Arrays"),
        
        # Test case 7: Complete program with function call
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
        """, "Complete factorial program"),
        
        # Test case 8: Loop control statements
        ("""
LOOP var i = 0, 10, 1
BEGIN
    IF i == 5
    BEGIN
        MOVEOUT
    END
    IF i % 2 == 0
    BEGIN
        NEXT
    END
    print i
END
        """, "Loop control statements"),
        
        # Test case 9: READ statements
        ("""
READ x
READ a, b
var arr[5]
READ arr(3)
        """, "READ statements"),
    ]
    
    for i, (source, description) in enumerate(test_cases):
        print(f"\n=== Test Case {i+1}: {description} ===")
        print(f"Source code:\n{source}")
        
        ast, errors = parse(source)
        
        if errors:
            print("Parsing errors:")
            for error in errors:
                print(f"  {error}")
        else:
            print("Parsing successful!")
            print_ast_summary(ast)

def print_ast_summary(ast):
    """Print a summary of the AST."""
    if not isinstance(ast, Program):
        print(f"AST root is not a Program node, but {type(ast).__name__}")
        return
    
    print(f"Program with {len(ast.statements)} top-level statements")
    
    function_count = sum(1 for stmt in ast.statements if isinstance(stmt, FunctionDeclaration))
    var_count = sum(1 for stmt in ast.statements if isinstance(stmt, VariableDeclaration))
    if_count = sum(1 for stmt in ast.statements if isinstance(stmt, IfStatement))
    loop_count = sum(1 for stmt in ast.statements if isinstance(stmt, LoopStatement))
    
    print(f"  - Function declarations: {function_count}")
    print(f"  - Variable declarations: {var_count}")
    print(f"  - If statements: {if_count}")
    print(f"  - Loop statements: {loop_count}")
    
    # Print function names
    if function_count > 0:
        functions = [stmt for stmt in ast.statements if isinstance(stmt, FunctionDeclaration)]
        print("Functions:")
        for func in functions:
            print(f"  - {func.name}({', '.join(func.parameters)})")

if __name__ == "__main__":
    test_parser() 