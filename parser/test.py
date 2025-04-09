tokens = [
    ('VAR', 'var'),
    ('IDENTIFIER', 'arr'),
    # ('EQUAL', '='),
    # ('LBRACKET', '['),

        ('LBRACKET', '['),
        # ('NUMBER', '1'), ('COMMA', ','),
        ('NUMBER', '2'),
        ('RBRACKET', ']'),

        ('LBRACKET', '['),
        # ('NUMBER', '3'), ('COMMA', ','),
        ('NUMBER', '4'),
        ('RBRACKET', ']'),

    # ('RBRACKET', ']'),
    ('NEWLINE', '\n')
]


from parser_main import parser

ast = parser(tokens)
import pprint
pprint.pprint(ast)
