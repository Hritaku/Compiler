# core_parser.py

from parser_var import parser_variable_declaration
from parser_comment import parser_comment
from parser_print import parser_print
from parser_function import parser_function
from parser_read import parser_read

def parser(tokens, current_index=0, innerCall=False):
    ast = []

    while current_index < len(tokens):
        if tokens[current_index][0] == 'VAR':
            node, current_index = parser_variable_declaration(tokens, current_index)
            ast.append(node)
        elif tokens[current_index][0] in ['COMMENT', 'COMMENTBEGIN']:
            node, current_index = parser_comment(tokens, current_index)
            if node:
                ast.append(node)
        elif tokens[current_index][0] in ['PRINT', 'PRINTLN']:
            node, current_index = parser_print(tokens, current_index)
            if node:
                ast.append(node)
        elif tokens[current_index][0] == 'FN':
            node, current_index = parser_function(tokens, current_index)
            if node:
                ast.append(node)
        elif tokens[current_index][0] == 'READ':
            node, current_index = parser_read(tokens, current_index)
            if node:
                ast.append(node)
        elif tokens[current_index][0] == 'END':
            if innerCall:
                current_index += 1
                return ast, current_index
            else:
                raise SyntaxError("Unexpected 'END'")
            
        elif tokens[current_index][0]=="NEWLINE":
            current_index+=1
        else:
            raise SyntaxError(f"Unknown token {tokens[current_index]} at index {current_index}")

    return ast
