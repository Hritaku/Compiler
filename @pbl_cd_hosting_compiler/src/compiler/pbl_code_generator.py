"""
PBL Code Generator - Simplified version for the web interface
"""

def generate_code(ast, output_file):
    """Generate Python code from the AST and write it to the output file"""
    with open(output_file, 'w') as f:
        # Write imports
        f.write("# Generated Python code from PBL source\n\n")
        
        # Write helper functions
        f.write("def pbl_print(*args):\n")
        f.write("    print(*args, end='')\n\n")
        
        f.write("def pbl_println(*args):\n")
        f.write("    print(*args)\n\n")
        
        # Write main program
        f.write("if __name__ == '__main__':\n")
        
        # Process statements
        for stmt in ast.statements:
            # Variable declaration
            if hasattr(stmt, '__class__') and stmt.__class__.__name__ == 'VariableDeclaration':
                if hasattr(stmt, 'is_array') and stmt.is_array:
                    # Array declaration
                    f.write(f"    {stmt.name} = [0] * {generate_expr(stmt.size)}\n")
                elif hasattr(stmt, 'initializer') and stmt.initializer:
                    # Variable with initializer
                    f.write(f"    {stmt.name} = {generate_expr(stmt.initializer)}\n")
                else:
                    # Variable without initializer
                    f.write(f"    {stmt.name} = None\n")
            
            # Print statement
            elif hasattr(stmt, '__class__') and stmt.__class__.__name__ == 'PrintStatement':
                args = ", ".join([generate_expr(expr) for expr in stmt.expressions])
                f.write(f"    pbl_println({args})\n")
            
            # Return statement
            elif hasattr(stmt, '__class__') and stmt.__class__.__name__ == 'ReturnStatement':
                if hasattr(stmt, 'value') and stmt.value:
                    f.write(f"    result = {generate_expr(stmt.value)}\n")
                else:
                    f.write("    result = None\n")
            
            # Comment
            elif hasattr(stmt, '__class__') and stmt.__class__.__name__ == 'CommentStatement':
                f.write(f"    # {stmt.text}\n")

def generate_expr(node):
    """Generate Python code for an expression"""
    if node is None:
        return "None"
    
    if hasattr(node, '__class__'):
        # Literal
        if node.__class__.__name__ == 'Literal':
            if isinstance(node.value, str):
                return f'"{node.value}"'
            return str(node.value)
        
        # Variable
        elif node.__class__.__name__ == 'Variable':
            return node.name
        
        # Binary expression
        elif node.__class__.__name__ == 'BinaryExpression':
            left = generate_expr(node.left)
            right = generate_expr(node.right)
            return f"({left} {node.operator} {right})"
        
        # Array access
        elif node.__class__.__name__ == 'ArrayAccess':
            index = generate_expr(node.index)
            return f"{node.name}[{index}]"
        
        # Function call
        elif node.__class__.__name__ == 'FunctionCall':
            args = ", ".join([generate_expr(arg) for arg in node.arguments])
            return f"{node.name}({args})"
    
    # Default case
    return str(node) 