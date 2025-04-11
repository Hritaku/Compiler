tokens = [
    ('PRINT', '='),
    ("LPAREN", "("),
        ("IDENTIFIER", "ALPAH"),
        ("MULTIPLY", "*"),
        ("LPAREN", "("),
            ("NUMBER", "3"),
            ("PLUS", "+"),
            ("NUMBER", "4"),
            ("PLUS", "+"),
            ("NUMBER", "4"),
        ("RPAREN", ")"),
    ("RPAREN", ")"),

    ('NEWLINE', '\n')
]

from parser_main import parser

ast = parser(tokens)
import pprint
pprint.pprint(ast)
