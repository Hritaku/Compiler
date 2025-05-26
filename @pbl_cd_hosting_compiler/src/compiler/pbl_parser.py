"""
PBL Parser Module - Simplified version for the web interface
"""

from typing import List, Optional, Any, Dict, Union, Tuple
from src.pbl_compiler_lexer import Token, TokenType, Lexer

# AST Node classes
class Node:
    """Base class for all AST nodes"""
    pass

class Program(Node):
    """Program node representing the entire program"""
    def __init__(self, statements=None):
        self.statements = statements if statements else []
    
    def __str__(self):
        return f"Program: {len(self.statements)} statements"

class VariableDeclaration(Node):
    """Variable declaration node"""
    def __init__(self, name, initializer=None, is_array=False, size=None):
        self.name = name
        self.initializer = initializer
        self.is_array = is_array
        self.size = size
    
    def __str__(self):
        if self.is_array:
            return f"VariableDeclaration: {self.name}[{self.size}]"
        return f"VariableDeclaration: {self.name} = {self.initializer}"

class FunctionDeclaration(Node):
    """Function declaration node"""
    def __init__(self, name, parameters, body):
        self.name = name
        self.parameters = parameters
        self.body = body
    
    def __str__(self):
        params_str = ", ".join(self.parameters)
        return f"FunctionDeclaration: {self.name}({params_str})"

class Block(Node):
    """Node for code blocks (BEGIN/END)."""
    def __init__(self, statements: List[Node]):
        self.statements = statements
    
    def __str__(self):
        return f"Block({len(self.statements)} statements)"

class IfStatement(Node):
    """If statement node"""
    def __init__(self, condition, then_branch, else_branch=None):
        self.condition = condition
        self.then_branch = then_branch
        self.else_branch = else_branch
    
    def __str__(self):
        return f"IfStatement: {self.condition}"

class LoopStatement(Node):
    """Loop statement node"""
    def __init__(self, init, condition, step, body):
        self.init = init
        self.condition = condition
        self.step = step
        self.body = body
    
    def __str__(self):
        return f"LoopStatement: {self.init}, {self.condition}, {self.step}"

class ReturnStatement(Node):
    """Return statement node"""
    def __init__(self, value=None):
        self.value = value
    
    def __str__(self):
        return f"ReturnStatement: {self.value}"

class NextStatement(Node):
    """Node for NEXT statements (continue)."""
    def __str__(self):
        return "Next"

class MoveoutStatement(Node):
    """Node for MOVEOUT statements (break)."""
    def __str__(self):
        return "Moveout"

class PrintStatement(Node):
    """Print statement node"""
    def __init__(self, expressions):
        self.expressions = expressions
    
    def __str__(self):
        return f"PrintStatement: {len(self.expressions)} expressions"

class ReadStatement(Node):
    """Node for READ statements."""
    def __init__(self, targets: List[Node]):
        self.targets = targets
    
    def __str__(self):
        return f"Read({len(self.targets)} targets)"

class BinaryExpression(Node):
    """Binary expression node"""
    def __init__(self, left, operator, right):
        self.left = left
        self.operator = operator
        self.right = right
    
    def __str__(self):
        return f"BinaryExpression: {self.left} {self.operator} {self.right}"

class UnaryExpression(Node):
    """Unary expression node"""
    def __init__(self, operator, right):
        self.operator = operator
        self.right = right
    
    def __str__(self):
        return f"UnaryExpression: {self.operator}{self.right}"

class CallExpression(Node):
    """Node for function calls."""
    def __init__(self, callee: str, arguments: List[Node]):
        self.callee = callee
        self.arguments = arguments
    
    def __str__(self):
        return f"Call({self.callee}, {len(self.arguments)} args)"

class ArrayLiteral(Node):
    """Node for array literals."""
    def __init__(self, elements: List[Node]):
        self.elements = elements
    
    def __str__(self):
        return f"Array({len(self.elements)} elements)"

class ArrayAccess(Node):
    """Array access node"""
    def __init__(self, name, index):
        self.name = name
        self.index = index
    
    def __str__(self):
        return f"ArrayAccess: {self.name}[{self.index}]"

class Literal(Node):
    """Literal node for constants"""
    def __init__(self, value):
        self.value = value
    
    def __str__(self):
        return f"Literal: {self.value}"

class Variable(Node):
    """Variable reference node"""
    def __init__(self, name):
        self.name = name
    
    def __str__(self):
        return f"Variable: {self.name}"

class CommentStatement(Node):
    """Comment statement node"""
    def __init__(self, text):
        self.text = text
    
    def __str__(self):
        return f"Comment: {self.text}"

class Parser:
    """Parser for the PBL language."""
    def __init__(self, tokens: List[Token]):
        self.tokens = tokens
        self.current = 0
        self.errors = []
    
    def parse(self) -> Program:
        """Parse the tokens and return an AST."""
        statements = []
        
        while not self.is_at_end():
            try:
                statement = self.declaration()
                if statement:
                    statements.append(statement)
            except ParseError as e:
                self.errors.append(str(e))
                self.synchronize()
        
        return Program(statements)
    
    # Helper methods
    def is_at_end(self) -> bool:
        """Check if we've reached the end of the token stream."""
        return self.peek().type == TokenType.EOF
    
    def peek(self) -> Token:
        """Return the current token without consuming it."""
        return self.tokens[self.current]
    
    def previous(self) -> Token:
        """Return the previously consumed token."""
        return self.tokens[self.current - 1]
    
    def advance(self) -> Token:
        """Consume the current token and return it."""
        if not self.is_at_end():
            self.current += 1
        return self.previous()
    
    def check(self, token_type: TokenType) -> bool:
        """Check if the current token is of the given type."""
        if self.is_at_end():
            return False
        return self.peek().type == token_type
    
    def match(self, *token_types: TokenType) -> bool:
        """Check if the current token matches any of the given types, and consume it if so."""
        for token_type in token_types:
            if self.check(token_type):
                self.advance()
                return True
        return False
    
    def consume(self, token_type: TokenType, message: str) -> Token:
        """Consume the current token if it's of the expected type, or raise an error."""
        if self.check(token_type):
            return self.advance()
        
        token = self.peek()
        raise ParseError(f"Line {token.line}, Column {token.column}: {message}")
    
    def synchronize(self):
        """Skip tokens until the beginning of the next statement."""
        self.advance()
        
        while not self.is_at_end():
            if self.previous().type == TokenType.NEWLINE:
                return
            
            if self.peek().type in [
                TokenType.VAR, TokenType.FN, TokenType.IF, 
                TokenType.LOOP, TokenType.PRINT, TokenType.PRINTLN,
                TokenType.READ, TokenType.RETURN, TokenType.BEGIN
            ]:
                return
            
            self.advance()
    
    # Parsing methods
    def declaration(self) -> Optional[Node]:
        """Parse a declaration."""
        if self.match(TokenType.VAR):
            return self.variable_declaration()
        elif self.match(TokenType.FN):
            return self.function_declaration()
        else:
            return self.statement()
    
    def variable_declaration(self) -> VariableDeclaration:
        """Parse a variable declaration."""
        name = self.consume(TokenType.IDENTIFIER, "Expected variable name").value
        
        initializer = None
        if self.match(TokenType.ASSIGN):
            initializer = self.expression()
        
        # Consume newline (optional in case of EOF)
        self.match(TokenType.NEWLINE)
        return VariableDeclaration(name, initializer)
    
    def function_declaration(self) -> FunctionDeclaration:
        """Parse a function declaration."""
        name = self.consume(TokenType.IDENTIFIER, "Expected function name").value
        
        self.consume(TokenType.LPAREN, "Expected '(' after function name")
        parameters = []
        
        if not self.check(TokenType.RPAREN):
            parameters.append(self.consume(TokenType.IDENTIFIER, "Expected parameter name").value)
            
            while self.match(TokenType.COMMA):
                parameters.append(self.consume(TokenType.IDENTIFIER, "Expected parameter name").value)
        
        self.consume(TokenType.RPAREN, "Expected ')' after parameters")
        
        # Consume optional newline after function signature
        self.match(TokenType.NEWLINE)
        
        # Parse function body
        self.consume(TokenType.BEGIN, "Expected 'BEGIN' after function signature")
        self.match(TokenType.NEWLINE)  # Consume newline after BEGIN
        
        body_statements = []
        while not self.check(TokenType.END) and not self.is_at_end():
            statement = self.declaration()
            if statement:
                body_statements.append(statement)
        
        self.consume(TokenType.END, "Expected 'END' at the end of function body")
        
        # Consume optional newline after END
        self.match(TokenType.NEWLINE)
        
        return FunctionDeclaration(name, parameters, Block(body_statements))
    
    def statement(self) -> Optional[Node]:
        """Parse a statement."""
        if self.match(TokenType.IF):
            return self.if_statement()
        elif self.match(TokenType.LOOP):
            return self.loop_statement()
        elif self.match(TokenType.PRINT):
            return self.print_statement(False)
        elif self.match(TokenType.PRINTLN):
            return self.print_statement(True)
        elif self.match(TokenType.READ):
            return self.read_statement()
        elif self.match(TokenType.RETURN):
            return self.return_statement()
        elif self.match(TokenType.NEXT):
            stmt = NextStatement()
            self.match(TokenType.NEWLINE)
            return stmt
        elif self.match(TokenType.MOVEOUT):
            stmt = MoveoutStatement()
            self.match(TokenType.NEWLINE)
            return stmt
        elif self.match(TokenType.BEGIN):
            return self.block()
        elif self.match(TokenType.COMMENT):
            # Skip comments
            self.match(TokenType.NEWLINE)
            return None
        elif self.match(TokenType.NEWLINE):
            # Skip empty lines
            return None
        else:
            return self.expression_statement()
    
    def if_statement(self) -> IfStatement:
        """Parse an if statement."""
        condition = self.expression()
        
        # Consume newline after condition
        self.match(TokenType.NEWLINE)
        
        # Parse then branch
        self.consume(TokenType.BEGIN, "Expected 'BEGIN' after if condition")
        self.match(TokenType.NEWLINE)
        
        then_statements = []
        while not self.check(TokenType.END) and not self.is_at_end():
            statement = self.declaration()
            if statement:
                then_statements.append(statement)
        
        self.consume(TokenType.END, "Expected 'END' at the end of if body")
        
        # Optional newline after END
        self.match(TokenType.NEWLINE)
        
        # Parse else branch (if any)
        else_branch = None
        if self.match(TokenType.ELSE):
            # Consume newline after ELSE
            self.match(TokenType.NEWLINE)
            
            # Parse else branch
            self.consume(TokenType.BEGIN, "Expected 'BEGIN' after else")
            self.match(TokenType.NEWLINE)
            
            else_statements = []
            while not self.check(TokenType.END) and not self.is_at_end():
                statement = self.declaration()
                if statement:
                    else_statements.append(statement)
            
            self.consume(TokenType.END, "Expected 'END' at the end of else body")
            
            # Optional newline after END
            self.match(TokenType.NEWLINE)
            
            else_branch = Block(else_statements)
        
        return IfStatement(condition, Block(then_statements), else_branch)
    
    def loop_statement(self) -> LoopStatement:
        """Parse a loop statement."""
        # LOOP syntax: LOOP var i = start, end, step
        self.consume(TokenType.VAR, "Expected 'var' after 'LOOP'")
        var_name = self.consume(TokenType.IDENTIFIER, "Expected loop variable name").value
        self.consume(TokenType.ASSIGN, "Expected '=' after loop variable")
        start = self.expression()
        
        self.consume(TokenType.COMMA, "Expected ',' after loop start value")
        end = self.expression()
        
        self.consume(TokenType.COMMA, "Expected ',' after loop end value")
        step = self.expression()
        
        # Consume newline after loop declaration
        self.match(TokenType.NEWLINE)
        
        # Parse loop body
        self.consume(TokenType.BEGIN, "Expected 'BEGIN' after loop declaration")
        self.match(TokenType.NEWLINE)
        
        body_statements = []
        while not self.check(TokenType.END) and not self.is_at_end():
            statement = self.declaration()
            if statement:
                body_statements.append(statement)
        
        self.consume(TokenType.END, "Expected 'END' at the end of loop body")
        
        # Optional newline after END
        self.match(TokenType.NEWLINE)
        
        return LoopStatement(var_name, start, end, step, Block(body_statements))
    
    def print_statement(self, newline: bool) -> PrintStatement:
        """Parse a print or println statement."""
        expressions = []
        
        if not self.check(TokenType.NEWLINE) and not self.is_at_end():
            expressions.append(self.expression())
            
            while self.match(TokenType.COMMA):
                expressions.append(self.expression())
        
        # Consume newline at the end of the statement
        self.match(TokenType.NEWLINE)
        
        return PrintStatement(expressions)
    
    def read_statement(self) -> ReadStatement:
        """Parse a READ statement."""
        targets = []
        
        targets.append(self.variable_or_array_access())
        
        while self.match(TokenType.COMMA):
            targets.append(self.variable_or_array_access())
        
        # Consume newline at the end of the statement
        self.match(TokenType.NEWLINE)
        
        return ReadStatement(targets)
    
    def variable_or_array_access(self) -> Union[Variable, ArrayAccess]:
        """Parse a variable or array access for READ statement."""
        name = self.consume(TokenType.IDENTIFIER, "Expected variable name").value
        var = Variable(name)
        
        if self.match(TokenType.LPAREN):
            # Array access with parentheses for READ statement
            index = self.expression()
            
            # Check for 2D array
            if self.match(TokenType.COMMA):
                second_index = self.expression()
                self.consume(TokenType.RPAREN, "Expected ')' after array indices")
                return ArrayAccess(ArrayAccess(var, index), second_index)
            
            self.consume(TokenType.RPAREN, "Expected ')' after array index")
            return ArrayAccess(var, index)
        
        return var
    
    def return_statement(self) -> ReturnStatement:
        """Parse a RETURN statement."""
        value = None
        if not self.check(TokenType.NEWLINE) and not self.is_at_end():
            value = self.expression()
        
        # Consume newline at the end of the statement
        self.match(TokenType.NEWLINE)
        
        return ReturnStatement(value)
    
    def block(self) -> Block:
        """Parse a block of statements."""
        # Consume newline after BEGIN
        self.match(TokenType.NEWLINE)
        
        statements = []
        while not self.check(TokenType.END) and not self.is_at_end():
            statement = self.declaration()
            if statement:
                statements.append(statement)
        
        self.consume(TokenType.END, "Expected 'END' at the end of block")
        
        # Optional newline after END
        self.match(TokenType.NEWLINE)
        
        return Block(statements)
    
    def expression_statement(self) -> Optional[Node]:
        """Parse an expression statement."""
        expr = self.expression()
        
        # Consume newline at the end of the statement
        self.match(TokenType.NEWLINE)
        
        return expr
    
    def expression(self) -> Node:
        """Parse an expression."""
        return self.assignment()
    
    def assignment(self) -> Node:
        """Parse an assignment expression."""
        expr = self.logical_or()
        
        if self.match(TokenType.ASSIGN):
            value = self.assignment()  # Right-associative
            
            if isinstance(expr, Variable):
                return VariableDeclaration(expr.name, value)
            elif isinstance(expr, ArrayAccess):
                # Handle array assignment
                return BinaryExpression(expr, self.previous(), value)
            
            raise ParseError(f"Line {self.previous().line}: Invalid assignment target")
        
        return expr
    
    def logical_or(self) -> Node:
        """Parse a logical OR expression."""
        expr = self.logical_and()
        
        while self.match(TokenType.OR):
            operator = self.previous()
            right = self.logical_and()
            expr = BinaryExpression(expr, operator, right)
        
        return expr
    
    def logical_and(self) -> Node:
        """Parse a logical AND expression."""
        expr = self.logical_xor()
        
        while self.match(TokenType.AND):
            operator = self.previous()
            right = self.logical_xor()
            expr = BinaryExpression(expr, operator, right)
        
        return expr
    
    def logical_xor(self) -> Node:
        """Parse a logical XOR expression."""
        expr = self.equality()
        
        while self.match(TokenType.XOR):
            operator = self.previous()
            right = self.equality()
            expr = BinaryExpression(expr, operator, right)
        
        return expr
    
    def equality(self) -> Node:
        """Parse an equality expression."""
        expr = self.comparison()
        
        while self.match(TokenType.EQUAL, TokenType.NOT_EQUAL):
            operator = self.previous()
            right = self.comparison()
            expr = BinaryExpression(expr, operator, right)
        
        return expr
    
    def comparison(self) -> Node:
        """Parse a comparison expression."""
        expr = self.term()
        
        while self.match(TokenType.LESS_THAN, TokenType.LESS_EQUAL, TokenType.GREATER_THAN, TokenType.GREATER_EQUAL):
            operator = self.previous()
            right = self.term()
            expr = BinaryExpression(expr, operator, right)
        
        return expr
    
    def term(self) -> Node:
        """Parse a term expression."""
        expr = self.factor()
        
        while self.match(TokenType.PLUS, TokenType.MINUS):
            operator = self.previous()
            right = self.factor()
            expr = BinaryExpression(expr, operator, right)
        
        return expr
    
    def factor(self) -> Node:
        """Parse a factor expression."""
        expr = self.unary()
        
        while self.match(TokenType.MULTIPLY, TokenType.DIVIDE, TokenType.MODULO):
            operator = self.previous()
            right = self.unary()
            expr = BinaryExpression(expr, operator, right)
        
        return expr
    
    def unary(self) -> Node:
        """Parse a unary expression."""
        if self.match(TokenType.MINUS, TokenType.NOT):
            operator = self.previous()
            right = self.unary()
            return UnaryExpression(operator, right)
        
        return self.call()
    
    def call(self) -> Node:
        """Parse a function call."""
        expr = self.primary()
        
        while True:
            if self.match(TokenType.LPAREN):
                expr = self.finish_call(expr)
            elif self.match(TokenType.LBRACKET):
                index = self.expression()
                self.consume(TokenType.RBRACKET, "Expected ']' after array index")
                expr = ArrayAccess(expr, index)
            else:
                break
        
        return expr
    
    def finish_call(self, callee: Node) -> Node:
        """Finish parsing a function call."""
        arguments = []
        
        if not self.check(TokenType.RPAREN):
            arguments.append(self.expression())
            
            while self.match(TokenType.COMMA):
                arguments.append(self.expression())
        
        self.consume(TokenType.RPAREN, "Expected ')' after function arguments")
        
        if isinstance(callee, Variable):
            return CallExpression(callee.name, arguments)
        
        raise ParseError(f"Line {self.previous().line}: Expected function name before '('")
    
    def primary(self) -> Node:
        """Parse a primary expression."""
        if self.match(TokenType.INTEGER):
            return Literal(int(self.previous().value), TokenType.INTEGER)
        elif self.match(TokenType.FLOAT):
            return Literal(float(self.previous().value), TokenType.FLOAT)
        elif self.match(TokenType.STRING):
            # Remove quotes from string literal
            value = self.previous().value[1:-1]
            return Literal(value, TokenType.STRING)
        elif self.match(TokenType.TRUE):
            return Literal(True, TokenType.TRUE)
        elif self.match(TokenType.FALSE):
            return Literal(False, TokenType.FALSE)
        elif self.match(TokenType.IDENTIFIER):
            return Variable(self.previous().value)
        elif self.match(TokenType.LPAREN):
            expr = self.expression()
            self.consume(TokenType.RPAREN, "Expected ')' after expression")
            return expr
        elif self.match(TokenType.LBRACKET):
            return self.array_literal()
        
        token = self.peek()
        raise ParseError(f"Line {token.line}, Column {token.column}: Unexpected token: {token.value}")
    
    def array_literal(self) -> ArrayLiteral:
        """Parse an array literal."""
        elements = []
        
        if not self.check(TokenType.RBRACKET):
            elements.append(self.expression())
            
            while self.match(TokenType.COMMA):
                elements.append(self.expression())
        
        self.consume(TokenType.RBRACKET, "Expected ']' after array elements")
        
        return ArrayLiteral(elements)

class ParseError(Exception):
    """Exception raised for parsing errors."""
    pass

def parse(source_code: str) -> Tuple[Optional[Program], List[str]]:
    """Parse the source code and return the AST and any errors."""
    lexer = Lexer(source_code)
    tokens = lexer.tokenize()
    
    parser = Parser(tokens)
    try:
        ast = parser.parse()
        return ast, parser.errors
    except Exception as e:
        return None, [str(e)] + parser.errors

# Example usage
if __name__ == "__main__":
    source_code = """
COMMENT Compute factorial of a number using recursion

fn fact(n)
BEGIN
    IF n <= 1
    BEGIN
        RETURN 1
    END
    ELSE
    BEGIN
        RETURN n * fact(n-1)
    END
END

READ num                
var result = fact(num)
println "Factorial of", num, "=", result
"""
    
    ast, errors = parse(source_code)
    
    if errors:
        print("Parsing errors:")
        for error in errors:
            print(f"  {error}")
    else:
        print("Parsing successful!")
        print(ast)
        
        # Print AST nodes
        def print_ast(node, indent=0):
            prefix = "  " * indent
            print(f"{prefix}{node}")
            
            if isinstance(node, Program) or isinstance(node, Block):
                for stmt in node.statements:
                    print_ast(stmt, indent + 1)
            elif isinstance(node, FunctionDeclaration):
                print_ast(node.body, indent + 1)
            elif isinstance(node, IfStatement):
                print_ast(node.condition, indent + 1)
                print(f"{prefix}  Then:")
                print_ast(node.then_branch, indent + 2)
                
                if node.else_branch:
                    print(f"{prefix}  Else:")
                    print_ast(node.else_branch, indent + 2)
            elif isinstance(node, LoopStatement):
                print(f"{prefix}  Body:")
                print_ast(node.body, indent + 1)
            elif isinstance(node, BinaryExpression):
                print_ast(node.left, indent + 1)
                print_ast(node.right, indent + 1)
            elif isinstance(node, UnaryExpression):
                print_ast(node.right, indent + 1)
            elif isinstance(node, CallExpression):
                for arg in node.arguments:
                    print_ast(arg, indent + 1)
            elif isinstance(node, VariableDeclaration) and node.initializer:
                print_ast(node.initializer, indent + 1)
            elif isinstance(node, PrintStatement):
                for expr in node.expressions:
                    print_ast(expr, indent + 1)
            elif isinstance(node, ReturnStatement) and node.value:
                print_ast(node.value, indent + 1)
        
        print("\nAST Structure:")
        print_ast(ast) 