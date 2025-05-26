#!/usr/bin/env python3

from pbl_parser import parse
from pbl_code_generator import generate_code

def debug_array_assignment():
    # Simple test case with array assignment
    source_code = """
var arr = [1, 2, 3, 4, 5]
arr[0] = 10
println arr
    """
    
    print("Source code:")
    print(source_code)
    
    # Parse the source code
    ast, parse_errors = parse(source_code)
    
    if parse_errors:
        print("Parsing errors:")
        for error in parse_errors:
            print(f"  {error}")
        return
    
    # Print AST structure
    print("\nAST Structure:")
    print_ast(ast)
    
    # Create a manual code generator to test
    import os
    output_file = "debug_manual_output.py"
    with open(output_file, 'w') as f:
        f.write("#!/usr/bin/env python3\n\n")
        f.write("arr = [1, 2, 3, 4, 5]\n")
        f.write("arr[0] = 10\n")
        f.write("print(arr)\n")
    
    if os.name != 'nt':
        os.chmod(output_file, 0o755)
    
    print(f"\nManually created test file: {output_file}")
    
    # Generate code using our code generator
    output_file = "debug_output.py"
    output_path = generate_code(ast, output_file)
    
    print(f"\nCode generated: {output_path}")
    with open(output_path, 'r') as f:
        generated_code = f.read()
    
    print("\nGenerated Python code:")
    print(generated_code)
    
    # Execute both files to compare
    import subprocess
    print("\nExecution of manual file:")
    subprocess.run(["python3", "debug_manual_output.py"], check=True)
    
    print("\nExecution of generated file:")
    subprocess.run(["python3", "debug_output.py"], check=True)

def print_ast(node, indent=0):
    """Recursively print the AST structure."""
    prefix = "  " * indent
    
    if node is None:
        print(f"{prefix}None")
        return
    
    print(f"{prefix}{type(node).__name__}: {node}")
    
    # Recursively print child nodes
    if hasattr(node, 'statements'):
        for stmt in node.statements:
            print_ast(stmt, indent + 1)
    elif hasattr(node, 'left') and hasattr(node, 'right'):
        print(f"{prefix}  Left: ")
        print_ast(node.left, indent + 2)
        if hasattr(node, 'operator'):
            print(f"{prefix}  Operator: {node.operator.value}")
        print(f"{prefix}  Right: ")
        print_ast(node.right, indent + 2)
    elif hasattr(node, 'initializer') and node.initializer:
        print(f"{prefix}  Initializer: ")
        print_ast(node.initializer, indent + 2)
    elif hasattr(node, 'elements'):
        for i, elem in enumerate(node.elements):
            print(f"{prefix}  Element {i}: ")
            print_ast(elem, indent + 2)
    elif hasattr(node, 'expressions'):
        for i, expr in enumerate(node.expressions):
            print(f"{prefix}  Expression {i}: ")
            print_ast(expr, indent + 2)

if __name__ == "__main__":
    debug_array_assignment() 