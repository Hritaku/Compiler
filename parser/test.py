tokens = [
    ('VAR', 'var'),
    ('IDENTIFIER', 'x'),
    ('EQUAL', '='),
    ('STRING', '"HELLO"'),
    ('NEWLINE', '\n')
]

from parser_main import parser

ast = parser(tokens)
import pprint
pprint.pprint(ast)
