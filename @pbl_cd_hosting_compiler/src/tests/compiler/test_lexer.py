#!/usr/bin/env python3

from pbl_compiler_lexer import Lexer, TokenType

def test_lexer():
    # Test cases for different language features
    test_cases = [
        # Variables and assignments
        ("var x = 10", ["VAR", "IDENTIFIER", "ASSIGN", "INTEGER", "EOF"]),
        ("var s = \"hello\"", ["VAR", "IDENTIFIER", "ASSIGN", "STRING", "EOF"]),
        ("var flag = TRUE", ["VAR", "IDENTIFIER", "ASSIGN", "TRUE", "EOF"]),
        
        # Arithmetic operations
        ("var a = 2 + 3 * 4", ["VAR", "IDENTIFIER", "ASSIGN", "INTEGER", "PLUS", "INTEGER", "MULTIPLY", "INTEGER", "EOF"]),
        ("var b = (10 - 5) / 2", ["VAR", "IDENTIFIER", "ASSIGN", "LPAREN", "INTEGER", "MINUS", "INTEGER", "RPAREN", "DIVIDE", "INTEGER", "EOF"]),
        
        # Logical expressions
        ("IF x > 0 AND y < 10", ["IF", "IDENTIFIER", "GREATER_THAN", "INTEGER", "AND", "IDENTIFIER", "LESS_THAN", "INTEGER", "EOF"]),
        ("var c = NOT (a == b)", ["VAR", "IDENTIFIER", "ASSIGN", "NOT", "LPAREN", "IDENTIFIER", "EQUAL", "IDENTIFIER", "RPAREN", "EOF"]),
        
        # Comments
        ("COMMENT This is a comment", ["COMMENT", "EOF"]),
        
        # Control structures
        ("""IF x > 0
BEGIN
    print "Positive"
END""", ["IF", "IDENTIFIER", "GREATER_THAN", "INTEGER", "NEWLINE", "BEGIN", "NEWLINE", "PRINT", "STRING", "NEWLINE", "END", "EOF"]),
        
        # Functions
        ("""fn add(a, b)
BEGIN
    RETURN a + b
END""", ["FN", "IDENTIFIER", "LPAREN", "IDENTIFIER", "COMMA", "IDENTIFIER", "RPAREN", "NEWLINE", "BEGIN", "NEWLINE", "RETURN", "IDENTIFIER", "PLUS", "IDENTIFIER", "NEWLINE", "END", "EOF"]),
        
        # Arrays
        ("var arr = [1, 2, 3]", ["VAR", "IDENTIFIER", "ASSIGN", "LBRACKET", "INTEGER", "COMMA", "INTEGER", "COMMA", "INTEGER", "RBRACKET", "EOF"]),
    ]
    
    # Run tests
    for i, (source, expected_token_types) in enumerate(test_cases):
        print(f"\nTest case {i+1}: {source}")
        print("-" * 40)
        
        lexer = Lexer(source)
        tokens = lexer.tokenize()
        
        actual_token_types = [token.type.name for token in tokens]
        
        # Display tokens
        for token in tokens:
            print(token)
        
        # Verify if token types match expected
        if actual_token_types == expected_token_types:
            print("\nPASS: Token types match expected")
        else:
            print("\nFAIL: Token types don't match expected")
            print(f"Expected: {expected_token_types}")
            print(f"Actual:   {actual_token_types}")

if __name__ == "__main__":
    test_lexer() 