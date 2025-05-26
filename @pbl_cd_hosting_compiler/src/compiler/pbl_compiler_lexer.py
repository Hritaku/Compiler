"""
PBL Compiler Lexer - Simplified version
"""

from enum import Enum, auto

class TokenType(Enum):
    """Token types for the PBL language"""
    IDENTIFIER = auto()
    NUMBER = auto()
    STRING = auto()
    KEYWORD = auto()
    OPERATOR = auto()
    PUNCTUATION = auto()
    COMMENT = auto()
    EOF = auto()

class Token:
    """Token class for the PBL language"""
    def __init__(self, type, value, line, column):
        self.type = type
        self.value = value
        self.line = line
        self.column = column
    
    def __str__(self):
        return f"Token({self.type}, '{self.value}', line={self.line}, col={self.column})"

class Lexer:
    """Lexer for the PBL language"""
    def __init__(self, source):
        self.source = source
        self.position = 0
        self.line = 1
        self.column = 1
        self.current_char = self.source[0] if self.source else None
    
    def advance(self):
        """Advance to the next character"""
        self.position += 1
        if self.position >= len(self.source):
            self.current_char = None
        else:
            self.current_char = self.source[self.position]
            if self.current_char == '\n':
                self.line += 1
                self.column = 1
            else:
                self.column += 1
    
    def tokenize(self):
        """Tokenize the source code"""
        tokens = []
        while self.current_char is not None:
            if self.current_char.isspace():
                self.advance()
            elif self.current_char.isalpha() or self.current_char == '_':
                tokens.append(self.identifier())
            elif self.current_char.isdigit():
                tokens.append(self.number())
            elif self.current_char == '"':
                tokens.append(self.string())
            elif self.current_char == '#':
                tokens.append(self.comment())
            elif self.current_char in '+-*/=<>!&|^%':
                tokens.append(self.operator())
            elif self.current_char in '()[]{},;:':
                tokens.append(self.punctuation())
            else:
                # Skip unknown characters
                self.advance()
        
        tokens.append(Token(TokenType.EOF, "", self.line, self.column))
        return tokens
    
    def identifier(self):
        """Process an identifier or keyword"""
        start_line = self.line
        start_column = self.column
        result = ""
        
        while self.current_char is not None and (self.current_char.isalnum() or self.current_char == '_'):
            result += self.current_char
            self.advance()
        
        # Check if it's a keyword
        keywords = ["var", "fn", "BEGIN", "END", "IF", "ELSE", "LOOP", "RETURN", "NEXT", "MOVEOUT", "COMMENT"]
        if result in keywords:
            return Token(TokenType.KEYWORD, result, start_line, start_column)
        
        return Token(TokenType.IDENTIFIER, result, start_line, start_column)
    
    def number(self):
        """Process a number"""
        start_line = self.line
        start_column = self.column
        result = ""
        
        while self.current_char is not None and self.current_char.isdigit():
            result += self.current_char
            self.advance()
        
        # Check for decimal point
        if self.current_char == '.':
            result += self.current_char
            self.advance()
            
            while self.current_char is not None and self.current_char.isdigit():
                result += self.current_char
                self.advance()
        
        return Token(TokenType.NUMBER, result, start_line, start_column)
    
    def string(self):
        """Process a string literal"""
        start_line = self.line
        start_column = self.column
        result = ""
        
        # Skip the opening quote
        self.advance()
        
        while self.current_char is not None and self.current_char != '"':
            result += self.current_char
            self.advance()
        
        # Skip the closing quote
        if self.current_char == '"':
            self.advance()
        
        return Token(TokenType.STRING, result, start_line, start_column)
    
    def comment(self):
        """Process a comment"""
        start_line = self.line
        start_column = self.column
        result = ""
        
        # Skip the # character
        self.advance()
        
        while self.current_char is not None and self.current_char != '\n':
            result += self.current_char
            self.advance()
        
        return Token(TokenType.COMMENT, result, start_line, start_column)
    
    def operator(self):
        """Process an operator"""
        start_line = self.line
        start_column = self.column
        result = self.current_char
        self.advance()
        
        # Handle multi-character operators
        if result in ['=', '!', '<', '>'] and self.current_char == '=':
            result += self.current_char
            self.advance()
        
        return Token(TokenType.OPERATOR, result, start_line, start_column)
    
    def punctuation(self):
        """Process punctuation"""
        start_line = self.line
        start_column = self.column
        result = self.current_char
        self.advance()
        
        return Token(TokenType.PUNCTUATION, result, start_line, start_column)

# Example usage
if __name__ == "__main__":
    source_code = """
COMMENT This is a simple PBL program

fn factorial(n)
BEGIN
    IF n <= 1
    BEGIN
        RETURN 1
    END
    ELSE
    BEGIN
        RETURN n * factorial(n-1)
    END
END

COMMENT BEGIN
    This is a multi-line comment
    explaining the main program
COMMENT END

var num = 5
var result = factorial(num)
println "Factorial of", num, "=", result
"""
    
    lexer = Lexer(source_code)
    tokens = lexer.tokenize()
    
    for token in tokens:
        print(token)

