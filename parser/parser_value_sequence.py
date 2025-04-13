def parseArithmeticExpression(tokens, current_index):
    result = []
    depth = 0

    while current_index < len(tokens) and tokens[current_index][0]!="NEWLINE":
        token_type, token_value = tokens[current_index]

        if token_type == "LPAREN":
            depth += 1
            current_index += 1

        elif token_type == "RPAREN":
            depth -= 1
            current_index += 1

        elif token_type in ["NUMBER", "IDENTIFIER"]:
            result.append({
                "depth": depth,
                "type": "numberLiteral" if token_type == "NUMBER" else "unknown",
                "value": token_value
            })
            current_index += 1

        elif token_type in ["PLUS", "MINUS", "MULTIPLY", "DIVIDE"]:
            result.append({
                "depth": depth,
                "type": "operator",
                "value": token_value
            })
            current_index += 1

        else:
            raise SyntaxError(f"Unexpected token {token_type} ({token_value}) at position {current_index}")

    return {
        "type": "arithmeticFlatExpression",
        "tokens": result
    }, current_index


def parseValueSequence(tokens, current_index):
    values = []

    import pdb;
    # pdb.set_trace()

    while current_index < len(tokens) and tokens[current_index][0] not in ["NEWLINE", "COMMA","RBRACKET"]:
        token_type, token_value = tokens[current_index]
        # pdb.set_trace()

        if token_type == "NUMBER":
            values.append({
                "type": "numberLiteral",
                "value": token_value
            })
            current_index += 1

        elif token_type == "STRING":
            values.append({
                "type": "stringLiteral",
                "value": token_value
            })
            current_index += 1

        elif token_type == "BOOLEAN":
            values.append({
                "type": "booleanLiteral",
                "value": token_value
            })
            current_index += 1

        elif token_type == "IDENTIFIER":
            values.append({
                "type": "unknown",
                "value": token_value
            })
            current_index += 1

        elif token_type == "LPAREN":
            expr, current_index = parseArithmeticExpression(tokens, current_index)
            values.append({
                "type": "arithmeticExpression",
                "value": expr
            })

        else:
            raise SyntaxError(f"Unexpected token {token_type} ({token_value}) at position {current_index}")
    import pdb
    # pdb.set_trace()
    return values, current_index
