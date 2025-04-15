tokens=[
    ('FN', 'fn'),
('IDENTIFIER', 'sum'),
('LPAREN', '('),
('IDENTIFIER', 'a'),
('COMMA', ','),
('IDENTIFIER', 'b'),
('RPAREN', ')'),
('NEWLINE', '\n'),
('BEGIN', 'BEGIN'),
('NEWLINE', '\n'),
('VAR', 'var'),
('IDENTIFIER', 'c'),
('EQUAL', '='),
('IDENTIFIER', 'hello'),
('IDENTIFIER', 'how'),
('STRING', ' are'),
('NEWLINE', '\n'),
('PRINT', 'print'),
('IDENTIFIER', 'c'),
('NEWLINE', '\n'),
('RETURN', 'RETURN'),
('IDENTIFIER', 'c'),
('NEWLINE', '\n'),
('END', 'END'),
]

from parser_main import parser

ast = parser(tokens)
import pprint
pprint.pprint(ast)
