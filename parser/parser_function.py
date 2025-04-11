from parser_main import parser

def parser_function(tokens, current_index):
    if tokens[current_index][0] != "FN":
        raise SyntaxError("Expected 'fn' keyword")
    current_index += 1

    if tokens[current_index][0] != "IDENTIFIER":
        raise SyntaxError("Expected function name")
    
    fnName = tokens[current_index][1]
    current_index += 1

    if tokens[current_index][0] != "LPAREN":
        raise SyntaxError("Expected '(' after function name")
    current_index += 1

    params = []
    while tokens[current_index][0] == "IDENTIFIER":
        params.append(tokens[current_index][1])
        current_index += 1

        if tokens[current_index][0] == "COMMA":
            current_index += 1
        elif tokens[current_index][0] == "RPAREN":
            break
        else:
            raise SyntaxError("Expected ',' or ')' in parameter list")

    current_index += 1  # skip RPAREN

    while tokens[current_index][0] == "NEWLINE":
        current_index += 1

    if tokens[current_index][0] != "BEGIN":
        raise SyntaxError("Expected 'BEGIN' to start function body")
    
    current_index+=1#skipped begin and wait for the part till the bodypart is processed 

    bodyPart, current_index = parser(tokens, current_index, innerCall=True)  # process function body

    ast_node = {
        "type": "functionDeclaration",
        "functionName": fnName,
        "parameteres": params,
        "body": bodyPart
    }

    return ast_node, current_index
