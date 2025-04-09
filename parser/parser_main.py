# [
    # ('VAR', 'var'),
    # ('IDENTIFIER', 'x'),
    # ('EQUAL', '='),
    # ('NUMBER', '10'),
    # ('NEWLINE', '\n'),

    # ('PRINT', 'print'),
    # ('IDENTIFIER', 'x'),
    # ('NEWLINE', '\n'),

    # ('FN', 'fn'),
    # ('IDENTIFIER', 'greet'),
    # ('LPAREN', '('),
    # ('IDENTIFIER', 'name'),
    # ('RPAREN', ')'),
    # ('NEWLINE', '\n'),

    # ('BEGIN', 'BEGIN'),
    # ('NEWLINE', '\n'),

    # ('PRINT', 'print'),
    # ('STRING', '"Hello"'),
    # ('COMMA', ','),
    # ('IDENTIFIER', 'name'),
    # ('NEWLINE', '\n'),

    # ('END', 'END'),
    # ('NEWLINE', '\n'),
# ]
from parser_var import parser_variable_declaration

def parser(tokens):
    ast = []
    current_index = 0

    while current_index < len(tokens):
        if tokens[current_index][0] == 'VAR':
            node, current_index = parser_variable_declaration(tokens, current_index)
            ast.append(node)

        else:
            raise SyntaxError(f"Unknown starting token {tokens[current_index]} at index {current_index}")

    return ast
