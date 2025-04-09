import re

# Define token specs
TOKEN_SPEC = [
    ('NUMBER',    r'\d+'),
    ('LET',       r'let'),
    ('PRINT',     r'print'),
    ('IDENT',     r'[a-zA-Z_][a-zA-Z0-9_]*'),
    ('EQUAL',     r'='),
    ('PLUS',      r'\+'),
    ('MINUS',     r'-'),
    ('STAR',      r'\*'),
    ('SLASH',     r'/'),
    ('LPAREN',    r'\('),
    ('RPAREN',    r'\)'),
    ('SEMICOLON', r';'),
    ('SKIP',      r'[ \t\n]+'),  # Ignore spaces, tabs, newlines
    ('MISMATCH',  r'.'),         # Catch-all for unexpected characters
]

# Combine regex
token_regex = '|'.join(f'(?P<{name}>{pattern})' for name, pattern in TOKEN_SPEC)

def tokenize(code):
    tokens = []
    for match in re.finditer(token_regex, code):
        kind = match.lastgroup
        value = match.group()
        if kind == 'SKIP':
            continue
        elif kind == 'MISMATCH':
            raise SyntaxError(f'Unexpected character: {value}')
        else:
            tokens.append((kind, value))
    return tokens

# Test
if __name__ == "__main__":
    code = """
    let x = 10;
    let y = x + 2 * 3;
    print(y);
    """
    tokens = tokenize(code)
    for token in tokens:
        print(token)
