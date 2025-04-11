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
from parser_print import parser_print
from parser_function import parser_function


def parser(tokens,current_index=0,innerCall=False):
    ast = []

    while current_index < len(tokens):
        if tokens[current_index][0] == 'VAR': #variable declaration , array declaration 
            node, current_index = parser_variable_declaration(tokens, current_index)
            ast.append(node)
        elif tokens[current_index][0] in ['COMMENT','COMMENTBEGIN']: #comments
            node,current_index=parser_comment(tokens,current_index)
            if(node!=None):
                ast.append(node)
        elif tokens[current_index][0] in ['PRINT','PRINTLN']: #print statemtents
            node,current_index=parser_print(tokens,current_index)
            if(node!=None):
                ast.append(node)
        elif tokens[current_index][0] in ['FN']: # functionss
            node,current_index=parser_function(tokens,current_index)
            if(node!=None):
                ast.append(node)
        elif tokens[current_index][0]=="END": #end of block 
            if innerCall:
                current_index+=1
                return ast,current_index
            else:
                raise SyntaxError
        
        

        else:
            raise SyntaxError(f"Unknown starting token {tokens[current_index]} at index {current_index}")

    return ast
