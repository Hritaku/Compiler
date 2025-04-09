def parser_comment(tokens, current_index):
    # Single-line comment
    if tokens[current_index][0] == "COMMENT":
        while current_index < len(tokens) and tokens[current_index][0] != "NEWLINE":
            current_index += 1
        if current_index < len(tokens) and tokens[current_index][0] == "NEWLINE":
            current_index += 1
        return None, current_index

    # Multi-line comment
    elif tokens[current_index][0] == "COMMENTBEGIN":
        current_index += 1
        while current_index < len(tokens) and tokens[current_index][0] != "COMMENTEND":
            current_index += 1
        if current_index >= len(tokens):
            raise SyntaxError("Unterminated multiline comment")
        
        current_index += 1  # Skip COMMENTEND

        if current_index < len(tokens) and tokens[current_index][0] == "NEWLINE":
            current_index += 1
        else:
            raise SyntaxError("Expected NEWLINE after COMMENTEND")
        return None, current_index

    else:
        raise SyntaxError(f"Expected COMMENT but got {tokens[current_index][0]}")
