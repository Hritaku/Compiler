# core_parser.py

from parser_var import parser_variable_declaration
from parser_comment import parser_comment
from parser_print import parser_print
from parser_function import parser_function
from parser_read import parser_read
from parser_return import parser_return

def parse_condition(tokens, current_index):
    """Parse a simple condition"""
    if current_index >= len(tokens):
        return None, current_index

    # Get left operand
    if tokens[current_index][0] not in ['IDENTIFIER', 'NUMBER']:
        return None, current_index
    left = tokens[current_index]
    current_index += 1

    # Get operator
    if current_index >= len(tokens) or tokens[current_index][0] not in ['GREATER', 'LESS', 'EQUAL_EQUAL', 'NOT_EQUAL']:
        return None, current_index
    operator = tokens[current_index]
    current_index += 1

    # Get right operand
    if current_index >= len(tokens) or tokens[current_index][0] not in ['IDENTIFIER', 'NUMBER']:
        return None, current_index
    right = tokens[current_index]
    current_index += 1

    return {
        'type': 'condition',
        'left': left,
        'operator': operator,
        'right': right
    }, current_index

def parser(tokens, current_index=0, innerCall=False):

    # import pdb;
    # pdb.set_trace()
    ast = []
    print('inside parser function ')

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
            print("got back")
            print(current_index)
            # import pdb;
            # pdb.set_trace()
            
        elif tokens[current_index][0] == 'FN':
            node, current_index = parser_function(tokens, current_index)
            if node:
                ast.append(node)
        elif tokens[current_index][0] == 'READ':
            node, current_index = parser_read(tokens, current_index)
            if node:
                ast.append(node)
        elif tokens[current_index][0] in ['WHILE', 'FOR']:
            # Skip loop tokens as they will be handled by the loop parser
            current_index += 1
        elif tokens[current_index][0] == 'END':
            if innerCall:
                current_index += 1
                return ast, current_index
            else:
                raise SyntaxError("Unexpected 'END'")
        elif tokens[current_index][0] == "NEWLINE":
            current_index += 1
        elif tokens[current_index][0]=="RETURN":
            node,current_index=parser_return(tokens,current_index)
            ast.append(node)
            print(current_index)
        elif tokens[current_index][0]=="EOF":
            return ast
        else:
            # Allow other tokens to be handled by specialized parsers
            current_index += 1

        # import pdb;
        # pdb.set_trace()

    return ast
