# INPUT FORMAT
# [
#   ('IF', 'if'),
#   ('IDENTIFIER', 'x'),
#   ('GREATER', '>'),
#   ('NUMBER', '10'),
#   ('AND', 'and'),
#   ('IDENTIFIER', 'y'),
#   ('LESS', '<'),
#   ('NUMBER', '5'),
#   ('NEWLINE', '\n'),
#   ('BEGIN', 'BEGIN'),
#   ('NEWLINE', '\n'),
#   ('PRINT', 'print'),
#   ('STRING', '"Complex condition met"'),
#   ('NEWLINE', '\n'),
#   ('END', 'END'),
#   ('NEWLINE', '\n')
# ]

def parse_condition(tokens, current_index):
    """Parse a condition expression (e.g., x > 10, y == 5)"""
    if current_index >= len(tokens):
        raise SyntaxError("Unexpected end of input while parsing condition")
    
    # Get the left operand
    left = tokens[current_index]
    current_index += 1
    
    # Get the comparison operator
    if current_index >= len(tokens):
        raise SyntaxError("Expected comparison operator after left operand")
    
    operator = tokens[current_index]
    if operator[0] not in ['EQUAL_EQUAL', 'NOT_EQUAL', 'GREATER', 'LESS', 
                          'GREATER_EQUAL', 'LESS_EQUAL']:
        raise SyntaxError(f"Expected comparison operator, got {operator}")
    current_index += 1
    
    # Get the right operand
    if current_index >= len(tokens):
        raise SyntaxError("Expected right operand after comparison operator")
    
    right = tokens[current_index]
    current_index += 1
    
    # Check for AND/OR operators
    if current_index < len(tokens) and tokens[current_index][0] in ['AND', 'OR']:
        logical_operator = tokens[current_index]
        current_index += 1
        right_condition, current_index = parse_condition(tokens, current_index)
        return {
            'type': 'complex_condition',
            'operator': logical_operator[0],
            'left': {
                'type': 'condition',
                'left': left,
                'operator': operator,
                'right': right
            },
            'right': right_condition
        }, current_index
    
    return {
        'type': 'condition',
        'left': left,
        'operator': operator,
        'right': right
    }, current_index

def parse_block(tokens, current_index):
    """Parse a block of statements between BEGIN and END"""
    if current_index >= len(tokens) or tokens[current_index][0] != 'BEGIN':
        raise SyntaxError("Expected BEGIN at start of block")
    current_index += 1
    
    statements = []
    while current_index < len(tokens) and tokens[current_index][0] != 'END':
        # Here we would call other parsers based on the token type
        # For now, we'll just collect the tokens
        statements.append(tokens[current_index])
        current_index += 1
    
    if current_index >= len(tokens) or tokens[current_index][0] != 'END':
        raise SyntaxError("Expected END at end of block")
    current_index += 1
    
    return statements, current_index

def parser_if_statement(tokens, current_index):
    """Parse an if-else statement"""
    if current_index >= len(tokens) or tokens[current_index][0] != 'IF':
        raise SyntaxError("Expected IF token")
    current_index += 1
    
    # Parse the condition
    condition, current_index = parse_condition(tokens, current_index)
    
    # Parse the if block
    if_block, current_index = parse_block(tokens, current_index)
    
    # Check for else block
    else_block = None
    if current_index < len(tokens) and tokens[current_index][0] == 'ELSE':
        current_index += 1
        else_block, current_index = parse_block(tokens, current_index)
    
    return {
        'type': 'if_statement',
        'condition': condition,
        'if_block': if_block,
        'else_block': else_block
    }, current_index
