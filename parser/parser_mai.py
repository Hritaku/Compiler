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
from parser_comment import parser_comment
from parser_if import parser_if_statement


def parser(tokens):
    ast = []
    current_index = 0

    while current_index < len(tokens):
        token_type = tokens[current_index][0]
        
        if token_type == 'VAR':
            node, current_index = parser_variable_declaration(tokens, current_index)
            ast.append(node)
        elif token_type in ['COMMENT', 'COMMENTBEGIN']:
            node, current_index = parser_comment(tokens, current_index)
            if node != None:
                ast.append(node)
        elif token_type == 'IF':
            node, current_index = parser_if_statement(tokens, current_index)
            ast.append(node)
        elif token_type == 'NEWLINE':
            # Skip newline tokens
            current_index += 1
        elif token_type == 'END':
            # Return when we hit an END token (for nested blocks)
            return ast, current_index + 1
        elif token_type == 'PRINT':
            # For now, just skip print statements
            while current_index < len(tokens) and tokens[current_index][0] != 'NEWLINE':
                current_index += 1
            current_index += 1
        else:
            raise SyntaxError(f"Unknown starting token {tokens[current_index]} at index {current_index}")

    return ast
