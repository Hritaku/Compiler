import re
from enum import Enum, auto

class TokenType(Enum):
    # Keywords
    VAR = 'VAR'
    IF = 'IF'
    ELSE = 'ELSE'
    LOOP = 'LOOP'
    BEGIN = 'BEGIN'
    END = 'END'
    COMMENT = 'COMMENT'
    COMMENTSTART = 'COMMENTSTART'
    COMMENTEND = 'COMMENTEND'
    READ = 'READ'
    PRINT = 'PRINT'
    PRINTLN = 'PRINTLN'
    NEXT = 'NEXT'
    MOVEOUT = 'MOVEOUT'
    TRUE = 'TRUE'
    FALSE = 'FALSE'
    FN = 'FN'
    RETURN = 'RETURN'
    AND = 'AND'
    OR = 'OR'
    NOT = 'NOT'
    XOR = 'XOR'
    
    # Operators
    PLUS = 'PLUS'
    MINUS = 'MINUS'
    MULTIPLY = 'MULTIPLY'
    DIVIDE = 'DIVIDE'
    MODULO = 'MODULO'
    INCREMENT = 'INCREMENT'
    DECREMENT = 'DECREMENT'
    POWER = 'POWER'
    FLOOR_DIVIDE = 'FLOOR_DIVIDE'
    
    # Comparison Operators
    EQUAL = 'EQUAL'
    EQUAL_EQUAL = 'EQUAL_EQUAL'
    NOT_EQUAL = 'NOT_EQUAL'
    GREATER = 'GREATER'
    LESS = 'LESS'
    GREATER_EQUAL = 'GREATER_EQUAL'
    LESS_EQUAL = 'LESS_EQUAL'
    
    # Bitwise Operators
    BITWISE_AND = 'BITWISE_AND'
    BITWISE_OR = 'BITWISE_OR'
    BITWISE_XOR = 'BITWISE_XOR'
    BITWISE_NOT = 'BITWISE_NOT'
    LEFT_SHIFT = 'LEFT_SHIFT'
    RIGHT_SHIFT = 'RIGHT_SHIFT'
    
    # Special Symbols
    LBRACKET = 'LBRACKET'
    RBRACKET = 'RBRACKET'
    LPAREN = 'LPAREN'
    RPAREN = 'RPAREN'
    COMMA = 'COMMA'
    DOLLAR = 'DOLLAR'
    INTERPOLATION = 'INTERPOLATION'
    
    # Literals
    NUMBER = 'NUMBER'
    STRING = 'STRING'
    IDENTIFIER = 'IDENTIFIER'
    NEWLINE = 'NEWLINE'
    EOF = 'EOF'

class Token:
    def __init__(self, type, value, line, column):
        self.type = type
        self.value = value
        self.line = line
        self.column = column
    
    def __str__(self):
        return f"Token({self.type}, {self.value}, line={self.line}, column={self.column})"

class LexerError(Exception):
    def __init__(self, message, line, column):
        self.message = message
        self.line = line
        self.column = column
        super().__init__(self.message)

class Lexer:
    def __init__(self, text):
        self.text = text
        self.pos = 0
        self.line = 1
        self.column = 1
        self.current_char = self.text[self.pos] if self.text else None
        self.error_messages = []
    
    def error(self, message):
        self.error_messages.append(f"Error at line {self.line}, column {self.column}: {message}")
        raise LexerError(message, self.line, self.column)
    
    def advance(self):
        if self.current_char == '\n':
            self.line += 1
            self.column = 1
        else:
            self.column += 1
            
        self.pos += 1
        if self.pos < len(self.text):
            self.current_char = self.text[self.pos]
        else:
            self.current_char = None
    
    def skip_whitespace(self):
        while self.current_char is not None and self.current_char.isspace():
            self.advance()
    
    def get_number(self):
        result = ''
        decimal_point = False
        
        while self.current_char is not None and (self.current_char.isdigit() or self.current_char == '.'):
            if self.current_char == '.':
                if decimal_point:
                    self.error("Invalid number: multiple decimal points")
                decimal_point = True
            result += self.current_char
            self.advance()
        
        try:
            return float(result) if decimal_point else int(result)
        except ValueError:
            self.error(f"Invalid number format: {result}")
    
    def get_identifier(self):
        result = ''
        while self.current_char is not None and (self.current_char.isalnum() or self.current_char == '_'):
            result += self.current_char
            self.advance()
        return result
    
    def get_string(self):
        result = ''
        self.advance()  # Skip opening quote
        
        while self.current_char is not None and self.current_char != '"':
            if self.current_char == '\\':  # Handle escape sequences
                self.advance()
                if self.current_char == 'n':
                    result += '\n'
                elif self.current_char == 't':
                    result += '\t'
                elif self.current_char == '"':
                    result += '"'
                elif self.current_char == '\\':
                    result += '\\'
                else:
                    self.error(f"Invalid escape sequence: \\{self.current_char}")
            else:
                result += self.current_char
            self.advance()
        
        if self.current_char != '"':
            self.error("Unclosed string literal")
        
        self.advance()  # Skip closing quote
        return result
    
    def get_next_token(self):
        try:
            while self.current_char is not None:
                # Save the starting position before processing the token
                start_line = self.line
                start_column = self.column
                
                if self.current_char.isspace():
                    if self.current_char == '\n':
                        self.advance()
                        return Token(TokenType.NEWLINE, '\n', start_line, start_column)
                    self.skip_whitespace()
                    continue
                
                if self.current_char.isalpha() or self.current_char == '_':
                    identifier = self.get_identifier()
                    # Special case for var and print - always lowercase
                    if identifier.upper() in ['VAR', 'PRINT']:
                        return Token(TokenType.VAR if identifier.upper() == 'VAR' else TokenType.PRINT, 
                                   identifier.lower(), start_line, start_column)
                    
                    # Handle comments
                    if identifier.upper() == 'COMMENT':
                        # Skip any whitespace after COMMENT
                        while self.current_char is not None and self.current_char.isspace() and self.current_char != '\n':
                            self.advance()
                        # Get the rest of the line as comment
                        comment = ''
                        while self.current_char is not None and self.current_char != '\n':
                            comment += self.current_char
                            self.advance()
                        return Token(TokenType.COMMENT, comment.strip(), start_line, start_column)
                    elif identifier.upper() == 'COMMENTSTART':
                        # Skip everything until COMMENTEND
                        comment = ''
                        while True:
                            # Skip to next word
                            while self.current_char is not None and not (self.current_char.isalpha() or self.current_char == '_'):
                                if self.current_char == '\n':
                                    comment += self.current_char
                                else:
                                    comment += ' '
                                self.advance()
                            if self.current_char is None:
                                self.error("Unclosed multi-line comment")
                            # Check if it's COMMENTEND
                            pos = self.pos
                            word = self.get_identifier()
                            if word.upper() == 'COMMENTEND':
                                return Token(TokenType.COMMENT, comment.strip(), start_line, start_column)
                            # Not COMMENTEND, add to comment and continue
                            comment += word
                    
                    # For all other keywords, must be uppercase
                    upper_identifier = identifier.upper()
                    keyword_map = {
                        'IF': TokenType.IF,
                        'ELSE': TokenType.ELSE,
                        'LOOP': TokenType.LOOP,
                        'BEGIN': TokenType.BEGIN,
                        'END': TokenType.END,
                        'READ': TokenType.READ,
                        'PRINT': TokenType.PRINT,
                        'PRINTLN': TokenType.PRINTLN,
                        'NEXT': TokenType.NEXT,
                        'MOVEOUT': TokenType.MOVEOUT,
                        'TRUE': TokenType.TRUE,
                        'FALSE': TokenType.FALSE,
                        'FN': TokenType.FN,
                        'RETURN': TokenType.RETURN,
                        'AND': TokenType.AND,
                        'OR': TokenType.OR,
                        'NOT': TokenType.NOT,
                        'XOR': TokenType.XOR
                    }
                    
                    if upper_identifier in keyword_map:
                        return Token(keyword_map[upper_identifier], identifier, start_line, start_column)
                    
                    return Token(TokenType.IDENTIFIER, identifier, start_line, start_column)
                
                if self.current_char.isdigit():
                    return Token(TokenType.NUMBER, self.get_number(), start_line, start_column)
                
                if self.current_char == '"':
                    return Token(TokenType.STRING, self.get_string(), start_line, start_column)
                
                # Handle operators and special characters
                if self.current_char == '+':
                    self.advance()
                    if self.current_char == '+':
                        self.advance()
                        return Token(TokenType.INCREMENT, '++', start_line, start_column)
                    return Token(TokenType.PLUS, '+', start_line, start_column)
                
                elif self.current_char == '-':
                    self.advance()
                    if self.current_char == '-':
                        self.advance()
                        return Token(TokenType.DECREMENT, '--', start_line, start_column)
                    return Token(TokenType.MINUS, '-', start_line, start_column)
                
                elif self.current_char == '*':
                    self.advance()
                    if self.current_char == '*':
                        self.advance()
                        return Token(TokenType.POWER, '**', start_line, start_column)
                    return Token(TokenType.MULTIPLY, '*', start_line, start_column)
                
                elif self.current_char == '/':
                    self.advance()
                    if self.current_char == '/':
                        self.advance()
                        return Token(TokenType.FLOOR_DIVIDE, '//', start_line, start_column)
                    return Token(TokenType.DIVIDE, '/', start_line, start_column)
                
                elif self.current_char == '%':
                    self.advance()
                    return Token(TokenType.MODULO, '%', start_line, start_column)
                
                elif self.current_char == '=':
                    self.advance()
                    if self.current_char == '=':
                        self.advance()
                        return Token(TokenType.EQUAL_EQUAL, '==', start_line, start_column)
                    return Token(TokenType.EQUAL, '=', start_line, start_column)
                
                elif self.current_char == '!':
                    self.advance()
                    if self.current_char == '=':
                        self.advance()
                        return Token(TokenType.NOT_EQUAL, '!=', start_line, start_column)
                    return Token(TokenType.BITWISE_NOT, '!', start_line, start_column)
                
                elif self.current_char == '>':
                    self.advance()
                    if self.current_char == '=':
                        self.advance()
                        return Token(TokenType.GREATER_EQUAL, '>=', start_line, start_column)
                    elif self.current_char == '>':
                        self.advance()
                        return Token(TokenType.RIGHT_SHIFT, '>>', start_line, start_column)
                    return Token(TokenType.GREATER, '>', start_line, start_column)
                
                elif self.current_char == '<':
                    self.advance()
                    if self.current_char == '=':
                        self.advance()
                        return Token(TokenType.LESS_EQUAL, '<=', start_line, start_column)
                    elif self.current_char == '<':
                        self.advance()
                        return Token(TokenType.LEFT_SHIFT, '<<', start_line, start_column)
                    return Token(TokenType.LESS, '<', start_line, start_column)
                
                elif self.current_char == '&':
                    self.advance()
                    return Token(TokenType.BITWISE_AND, '&', start_line, start_column)
                
                elif self.current_char == '|':
                    self.advance()
                    return Token(TokenType.BITWISE_OR, '|', start_line, start_column)
                
                elif self.current_char == '^':
                    self.advance()
                    return Token(TokenType.BITWISE_XOR, '^', start_line, start_column)
                
                elif self.current_char == '[':
                    self.advance()
                    return Token(TokenType.LBRACKET, '[', start_line, start_column)
                
                elif self.current_char == ']':
                    self.advance()
                    return Token(TokenType.RBRACKET, ']', start_line, start_column)
                
                elif self.current_char == '(':
                    self.advance()
                    return Token(TokenType.LPAREN, '(', start_line, start_column)
                
                elif self.current_char == ')':
                    self.advance()
                    return Token(TokenType.RPAREN, ')', start_line, start_column)
                
                elif self.current_char == ',':
                    self.advance()
                    return Token(TokenType.COMMA, ',', start_line, start_column)
                
                elif self.current_char == '$':
                    self.advance()
                    if self.current_char == '[':
                        self.advance()
                        var_name = self.get_identifier()
                        if self.current_char != ']':
                            self.error("Expected ']' after variable name in interpolation")
                        self.advance()
                        return Token(TokenType.INTERPOLATION, var_name, start_line, start_column)
                    return Token(TokenType.DOLLAR, '$', start_line, start_column)
                
                else:
                    self.error(f"Invalid character: {self.current_char}")
            
            return Token(TokenType.EOF, None, self.line, self.column)
        except Exception as e:
            self.error(str(e))

def tokenize_file(input_file, output_file):
    try:
        # Read input file
        with open(input_file, 'r') as f:
            text = f.read()
        
        # Create lexer
        lexer = Lexer(text)
        tokens = []
        
        # Get all tokens
        while True:
            token = lexer.get_next_token()
            tokens.append((token.type.name, token.value))
            if token.type == TokenType.EOF:
                break
        
        # Write tokens to output file
        with open(output_file, 'w') as f:
            for token_type, token_value in tokens:
                f.write(f"({token_type}, {repr(token_value)})\n")
        
        return tokens
    except Exception as e:
        print(f"Error: {str(e)}")
        return None

# Example usage
if __name__ == "__main__":
    # Test cases
    test_cases = [
        # 1. Basic Variable Declarations
        "var x",                    # Simple declaration
        "var x = 10",              # Number assignment
        'var name = "Shivam"',     # String assignment
        "var flag = TRUE",         # Boolean assignment
        "var flag = FALSE",        # Boolean assignment
        
        # 2. Array Declarations
        "var arr = [1,2,3]",       # 1D array with values
        "var arr[5]",              # 1D array size declaration
        "var matrix[2][3]",        # 2D array size declaration
        "var mat = [[1,2],[3,4]]", # 2D array with values
        
        # 3. Arithmetic Operations
        "var sum = 10 + 20",       # Addition
        "var diff = 30 - 10",      # Subtraction
        "var prod = 5 * 6",        # Multiplication
        "var div = 20 / 4",        # Division
        "var mod = 10 % 3",        # Modulo
        
        # 4. Logical Operations
        "var result = TRUE AND FALSE",  # AND operation
        "var result = TRUE OR FALSE",   # OR operation
        "var result = NOT TRUE",        # NOT operation
        "var result = TRUE XOR FALSE",  # XOR operation
        
        # 5. Control Structures
        "IF x > 10",               # If condition
        "IF x > 10 BEGIN",         # If with BEGIN
        "ELSE BEGIN",              # Else block
        "LOOP var i = 0, 10, 1",   # Loop declaration
        "NEXT",                    # Next statement
        "MOVEOUT",                 # Break statement
        
        # 6. Function Declarations
        "fn add(a, b)",            # Function declaration
        "RETURN result",           # Return statement
        
        # 7. I/O Operations
        "READ x",                  # Read input
        "print x",                 # Print statement
        "println",                 # Print newline
        'print "Hello"',           # Print string
        "print $[variable]",       # Print variable interpolation
        
        # 8. Complex Expressions
        "var x = (10 + 20) * 3",  # Parentheses
        "var arr = [1+2, 3*4, 5/2]", # Array with expressions
        "var mat = [[1+1, 2*2], [3-1, 4/2]]", # 2D array with expressions
        
        # 9. Comments
        "COMMENT This is a comment",  # Single line comment
        "COMMENT BEGIN",              # Multi-line comment start
        "Multiple lines",             # Comment content
        "COMMENT END",                # Multi-line comment end
        
        # 10. Edge Cases
        "var _name = 10",          # Identifier starting with underscore
        "var name123 = 10",        # Identifier with numbers
        'var str = "Hello\nWorld"', # String with newline
        "var x = 10 + -5",         # Negative number
        "var arr = []",            # Empty array
        "var mat = [[]]",          # Empty 2D array
    ]
    
    print("Testing Lexer\n" + "="*50)
    
    for i, program in enumerate(test_cases):
        print(f"\nTest Case {i+1}: {program}")
        print("-"*30)
        
        # Create test files
        input_file = f"test_input_{i+1}.mini"
        output_file = f"test_output_{i+1}.txt"
        
        # Write test case to input file
        with open(input_file, 'w') as f:
            f.write(program)
        
        # Tokenize and save results
        tokens = tokenize_file(input_file, output_file)
        
        if tokens:
            print("\nGenerated Tokens:")
            for token_type, token_value in tokens:
                print(f"{token_type}: {token_value}")
        
        print("\n" + "="*50)

# In run_lexer.py
input_file = "test.mini"
output_file = "tokens.txt"
tokens = tokenize_file(input_file, output_file) 