#INPUT FORMAT
# [
#   ('VAR', 'var'),
#   ('IDENTIFIER', 'arr'),
#   ('EQUAL', '='),
#   ('LBRACKET', '['),
#   ('NUMBER', '1'), ('COMMA', ','),
#   ('NUMBER', '2'), ('COMMA', ','),
#   ('NUMBER', '3'),
#   ('RBRACKET', ']'),
#   ('NEWLINE', '\n')
# ]


# Possiblities
# var x
# var x = 10
# var name = Shivam
# var arr = [1,2,3]
# var arr[5]
# var matrix[2][3]
# var mat = [[1,2],[3,4]]

from parser_value_sequence import parseValueSequence

# def getValue(token, current_index):
#     if token[0] == "STRING":
#         content_type = "stringLiteral"
#     elif token[0] == "NUMBER":
#         content_type = "numberLiteral"
#     elif token[0] == "BOOLEAN":
#         content_type = "booleanLiteral"
#     else:
#         raise SyntaxError(f"Expected STRING, NUMBER, BOOLEAN but got {token[1]} at position {current_index}")
    
#     content = token[1]
#     current_index += 1
#     return content, content_type, current_index


def getzeroes(x):
    return [{"type": "numberLiteral", "value": 0} for _ in range(x)]


def parseArraySizeValues(tokens, current_index):
    sizes = []

    while tokens[current_index][0] != "NEWLINE":
        if tokens[current_index][0] != "LBRACKET":
            raise SyntaxError(f"Expected '[' but got {tokens[current_index][1]} at position {current_index}")

        current_index += 1
        if tokens[current_index][0] != "NUMBER":
            raise SyntaxError(f"Expected NUMBER inside array declaration but got {tokens[current_index][1]} at position {current_index}")

        sizes.append(int(tokens[current_index][1]))  # store int size
        current_index += 1

        if tokens[current_index][0] != "RBRACKET":
            raise SyntaxError(f"Expected ']' but got {tokens[current_index][1]} at position {current_index}")
        
        current_index += 1

    current_index+=1#skip newline

    total_elements = 1
    for size in sizes:
        total_elements *= size

    zeroes = getzeroes(total_elements)

    return {
        "type": "arrayVariable",
        "dimensions": sizes,
        "values": zeroes
    }, current_index

def parseArrayLiteral(tokens, current_index):
    # assumes we are at LBRACKET already
    def parse_inner_array(tokens, current_index):
        import pdb;
        # pdb.set_trace()
        values = []
        current_index += 1  # skip LBRACKET

        while tokens[current_index][0] != "RBRACKET":
            if tokens[current_index][0] == "LBRACKET":
                sub_array, current_index = parse_inner_array(tokens, current_index)
                values.append(sub_array)
            elif tokens[current_index][0] in ["NUMBER", "STRING", "BOOLEAN"]:
                # pdb.set_trace()
                value, current_index = parseValueSequence(tokens, current_index)
                # pdb.set_trace()

                values.append(value)
            elif tokens[current_index][0] == "COMMA":
                current_index += 1
            else:
                raise SyntaxError(f"Invalid array element at {current_index}: {tokens[current_index]}")

        current_index += 1  # skip RBRACKET
        return values, current_index

    values, current_index = parse_inner_array(tokens, current_index)

    # determine dimensions
    if all(isinstance(v, list) and len(v) == 1 and isinstance(v[0], dict) for v in values):
        # Example: [[{'type': ..., 'value': ...}], ...]
        dimensions = [len(values)]  # 1D
    elif all(
        isinstance(v, list) and 
        all(isinstance(cell, list) and len(cell) == 1 and isinstance(cell[0], dict) for cell in v)
        for v in values
    ):
        # Example: [[[{...}], [{...}]], [[{...}], [{...}]]]
        row_count = len(values)
        col_count = len(values[0]) if row_count > 0 else 0
        dimensions = [row_count, col_count]  # 2D
    else:
        raise SyntaxError("Mixed or invalid array structure")
    
    if(tokens[current_index][0]!="NEWLINE") :
        print("error agya")
    current_index+=1;#skipping newline

    return {
        "type": "arrayVariable",
        "dimensions": dimensions,
        "values": values
    }, current_index


def parser_variable_declaration(tokens, current_index):
    current_index += 1  # skip VAR

    if tokens[current_index][0] != "IDENTIFIER":
        raise SyntaxError(f"Expected VARIABLE NAME but got {tokens[current_index][1]} at position {current_index}")
    
    var_name = tokens[current_index][1]
    current_index += 1

    ast_node = {
        "type": "VariableDeclaration",
        "name": var_name,
        "value": None
    }

    if tokens[current_index][0] == "EQUAL":
        current_index += 1

        if tokens[current_index][0] == "LBRACKET":
            ast_node["value"], current_index = parseArrayLiteral(tokens, current_index)

        elif tokens[current_index][0] in ["NUMBER", "STRING", "BOOLEAN","LPAREN","IDENTIFIER"]:
            values,current_index=parseValueSequence(tokens,current_index)

            if tokens[current_index][0] != "NEWLINE":
                raise SyntaxError(f"Expected NEWLINE after value but got {tokens[current_index][1]} at position {current_index}")
            
            ast_node["value"] = {
                "type": "normalVariable",
                "dimensions": 1,
                "values":values
            }

            current_index += 1  # skip NEWLINE

        else:
            raise SyntaxError(f"Expected value after '=' at position {current_index}")

    elif tokens[current_index][0] == "LBRACKET":
        ast_node["value"], current_index = parseArraySizeValues(tokens, current_index)

    elif tokens[current_index][0] == "NEWLINE":
        ast_node["value"] = {
            "type": "normalVariable",
            "dimensions": 1,
            "values": [{"type": "numberLiteral", "value": 0}]
        }
        current_index += 1

    else:
        raise SyntaxError(f"Unexpected token {tokens[current_index][1]} at position {current_index}")

    return ast_node, current_index

    


# Output

# {
#     type:"VariableDeclaration"
#     name:"variable name "
#     value:{
#         type:"normalVariable"/"arrayVariable",
#         dimenstions:1/2/3,
#         values:[
#             {
#                 type:"numericalLiteral"/"stringLiteral"/"booleanLiteral"
#                 value:
#             }  
#         ]

#     }
# }