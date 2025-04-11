def parser_read(tokens, current_index):
    content = []

    current_index += 1  # Skip 'READ'

    while True:
        if tokens[current_index][0] != "IDENTIFIER":
            raise SyntaxError("Expected identifier")

        var_name = tokens[current_index][1]
        current_index += 1

        quantity = None
        if tokens[current_index][0] == "LPAREN":
            current_index += 1
            if tokens[current_index][0] != "NUMBER":
                raise SyntaxError("Expected number inside array read")

            quantity = tokens[current_index][1]
            current_index += 1

            if tokens[current_index][0] != "RPAREN":
                raise SyntaxError("Expected closing ')' in array read")
            current_index += 1

        content.append({
            "variable": var_name,
            "quantity": quantity
        })

        if tokens[current_index][0] == "COMMA":
            current_index += 1
        elif tokens[current_index][0] == "NEWLINE":
            current_index += 1
            break
        else:
            raise SyntaxError("Expected ',' or newline after read variable")

    ast_node = {
        "type": "readingInput",
        "content": content
    }

    return ast_node, current_index
