# [
    # ('VAR', 'var'),
    # ('IDENTIFIER', 'x'),
    # ('EQUAL', '='),
    # ('NUMBER', '10'),
    # ('NEWLINE', '\n'),

    # ('PRINT', 'print'),
    # ('IDENTIFIER', 'x'),
    # ('NEWLINE', '\n'),

    # ('FN', 'fn'),
    # ('IDENTIFIER', 'greet'),
    # ('LPAREN', '('),
    # ('IDENTIFIER', 'name'),
    # ('RPAREN', ')'),
    # ('NEWLINE', '\n'),

    # ('BEGIN', 'BEGIN'),
    # ('NEWLINE', '\n'),

    # ('PRINT', 'print'),
    # ('STRING', '"Hello"'),
    # ('COMMA', ','),
    # ('IDENTIFIER', 'name'),
    # ('NEWLINE', '\n'),

    # ('END', 'END'),
    # ('NEWLINE', '\n'),
# ]
# 

from core_parser import Parser
from parser_loop import LoopParser

class MainParser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.current = 0
        self.core_parser = Parser(tokens)
        self.loop_parser = LoopParser(tokens)

    def parse_statement(self):
        """Parse a single statement"""
        if self.current >= len(self.tokens):
            return None

        # Try parsing a loop first
        loop = self.loop_parser.parse_loop()
        if loop:
            return loop

        # Try parsing other statements using the core parser
        statement = self.core_parser.parse_statement()
        if statement:
            return statement

        return None

    def parse(self):
        """Parse the entire program"""
        program = []
        while self.current < len(self.tokens):
            statement = self.parse_statement()
            if statement:
                program.append(statement)
            else:
                self.current += 1
        return program

