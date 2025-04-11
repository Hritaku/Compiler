tokens = [
    ('FN', 'fn'),
    ('IDENTIFIER', 'add'),
    ('LPAREN', '('),
    ('IDENTIFIER', 'a'),
    ('COMMA', ','),
    ('IDENTIFIER', 'b'),
    ('RPAREN', ')'),
    ('NEWLINE', '\n'),
    ('BEGIN', 'BEGIN'),
    ('NEWLINE', '\n'),
    ('PRINT', 'PRINT'),
    ('LPAREN', '('),
        ('IDENTIFIER', 'a'),
        ('MULTIPLY', '*'),
        ('LPAREN', '('),
            ('NUMBER', '3'),
            ('PLUS', '+'),
            ('NUMBER', '4'),
            ('PLUS', '+'),
            ('NUMBER', '4'),
        ('RPAREN', ')'),
    ('RPAREN', ')'),
    ('NEWLINE', '\n'),
    ('END', 'END'),
    ('NEWLINE', '\n')
]


from parser_main import parser

ast = parser(tokens)
import pprint
pprint.pprint(ast)
