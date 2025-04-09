def generate_expr(expr):
    if expr[0] == 'number':
        return str(expr[1])
    elif expr[0] == 'ident':
        return expr[1]
    elif expr[0] == 'binop':
        op = expr[1]
        left = generate_expr(expr[2])
        right = generate_expr(expr[3])
        return f'({left} {op} {right})'
    else:
        raise ValueError(f'Unknown expr type: {expr[0]}')

def generate_code(ast):
    lines = []
    for stmt in ast:
        if stmt[0] == 'let':
            name = stmt[1]
            expr = generate_expr(stmt[2])
            lines.append(f"{name} = {expr}")
        elif stmt[0] == 'print':
            expr = generate_expr(stmt[1])
            lines.append(f"print({expr})")
        else:
            raise ValueError(f'Unknown statement type: {stmt[0]}')
    return '\n'.join(lines)

# Example test
if __name__ == "__main__":
    from parser import Parser
    from tokenizer import tokenize

    code = """
    let x = 10;
    let y = x + 2 * 3;
    print(y);
    """

    tokens = tokenize(code)
    parser = Parser(tokens)
    ast = parser.parse()

    py_code = generate_code(ast)
    print("Generated Python Code:\n")
    print(py_code)

    print("\n--- Running Code ---")
    exec(py_code)
