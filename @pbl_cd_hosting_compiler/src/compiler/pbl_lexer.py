from pygments.lexer import RegexLexer, words, include, bygroups
from pygments.token import *

class PBLLexer(RegexLexer):
    """
    Lexer for the Simple & Powerful Programming Language.
    """
    name = 'PBL'
    aliases = ['pbl']
    filenames = ['*.pbl']

    # List of reserved keywords from documentation
    keywords = (
        'var', 'fn', 'BEGIN', 'END', 'print', 'println', 'READ', 
        'COMMENT', 'IF', 'ELSE IF', 'ELSE', 'LOOP', 'NEXT', 
        'MOVEOUT', 'RETURN'
    )

    # Boolean literals and logical operators
    boolean_keywords = ('TRUE', 'FALSE')
    logical_operators = ('NOT', 'AND', 'OR', 'XOR')

    tokens = {
        'root': [
            # Whitespace
            (r'\s+', Text.Whitespace),
            
            # Comments
            (r'COMMENT BEGIN', Comment.Multiline, 'multiline_comment'),
            (r'COMMENT.*?$', Comment.Single),
            
            # Literals
            (r'"[^"\\]*(?:\\.[^"\\]*)*"', String),  # String literals with escape support
            (r'\d+\.\d+', Number.Float),  # Float literals
            (r'\d+', Number.Integer),  # Integer literals
            
            # Keywords
            (words(keywords, suffix=r'\b'), Keyword),
            (words(boolean_keywords, suffix=r'\b'), Keyword.Constant),
            (words(logical_operators, suffix=r'\b'), Operator.Word),
            
            # Operators
            (r'[\+\-\*/%]', Operator),  # Arithmetic operators
            (r'<=|>=|==|!=|<|>', Operator),  # Comparison operators
            (r'=', Operator),  # Assignment operator
            (r'[\(\),\[\]]', Punctuation),  # Parentheses, brackets, comma
            
            # Identifiers
            (r'[a-zA-Z_][a-zA-Z0-9_]*', Name),
        ],
        'multiline_comment': [
            (r'[^C]+', Comment.Multiline),
            (r'COMMENT END', Comment.Multiline, '#pop'),
            (r'C', Comment.Multiline),
        ],
    }

# For testing the lexer
if __name__ == '__main__':
    import sys
    from pygments import highlight
    from pygments.formatters import TerminalFormatter
    
    code = """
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
    
    print(highlight(code, PBLLexer(), TerminalFormatter())) 