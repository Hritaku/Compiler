# Tokenizer se jo tokens aaye hain, unhe use karke ye dekhta hai ki wo code valid hai ya nahi (according to grammar), aur agar valid hai, toh ek structured tree (AST = Abstract Syntax Tree) banata hai.



from tokenizer import tokenize

class Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.pos = 0

    def peek(self):
        return self.tokens[self.pos] if self.pos < len(self.tokens) else (None, None)

    def match(self, expected_type):
        token = self.peek()
        if token[0] == expected_type:
            self.pos += 1
            return token[1]
        raise SyntaxError(f'Expected {expected_type}, got {token[0]}')

    def parse(self):
        statements = []
        while self.peek()[0] is not None:
            stmt = self.parse_statement()
            statements.append(stmt)
        return statements

    def parse_statement(self):
        tok_type, _ = self.peek()
        if tok_type == 'LET':
            return self.parse_let()
        elif tok_type == 'PRINT':
            return self.parse_print()
        else:
            raise SyntaxError(f"Unknown statement: {tok_type}")

    def parse_let(self):
        self.match('LET')
        name = self.match('IDENT')
        self.match('EQUAL')
        expr = self.parse_expression()
        self.match('SEMICOLON')
        return ('let', name, expr)

    def parse_print(self):
        self.match('PRINT')
        self.match('LPAREN')
        expr = self.parse_expression()
        self.match('RPAREN')
        self.match('SEMICOLON')
        return ('print', expr)

    def parse_expression(self):
        expr = self.parse_term()
        while self.peek()[0] in ('PLUS', 'MINUS'):
            op = self.match(self.peek()[0])
            right = self.parse_term()
            expr = ('binop', op, expr, right)
        return expr

    def parse_term(self):
        expr = self.parse_factor()
        while self.peek()[0] in ('STAR', 'SLASH'):
            op = self.match(self.peek()[0])
            right = self.parse_factor()
            expr = ('binop', op, expr, right)
        return expr

    def parse_factor(self):
        tok_type, tok_val = self.peek()
        if tok_type == 'NUMBER':
            self.match('NUMBER')
            return ('number', int(tok_val))
        elif tok_type == 'IDENT':
            self.match('IDENT')
            return ('ident', tok_val)
        elif tok_type == 'LPAREN':
            self.match('LPAREN')
            expr = self.parse_expression()
            self.match('RPAREN')
            return expr
        else:
            raise SyntaxError(f"Unexpected token in expression: {tok_type}")

if __name__ == "__main__":
    code = """
    let x = 10;
    let y = x + 2 * 3;
    print(y);
    """
    tokens = tokenize(code)
    parser = Parser(tokens)
    ast = parser.parse()
    from pprint import pprint
    pprint(ast)
