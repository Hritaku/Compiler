from typing import Dict, List, Optional, Set
from pbl_parser import (
    Node, Program, VariableDeclaration, FunctionDeclaration, Block,
    IfStatement, LoopStatement, ReturnStatement, NextStatement, 
    MoveoutStatement, PrintStatement, ReadStatement, BinaryExpression,
    UnaryExpression, CallExpression, ArrayLiteral, ArrayAccess,
    Literal, Variable
)

# Symbol classes
class Symbol:
    """Base class for all symbols."""
    def __init__(self, name: str):
        self.name = name
    
    def __str__(self):
        return self.name
    
    def __repr__(self):
        return f"<{self.__class__.__name__}(name='{self.name}')>"

class BuiltinTypeSymbol(Symbol):
    """Symbol representing a built-in type."""
    def __init__(self, name: str):
        super().__init__(name)

class VarSymbol(Symbol):
    """Symbol representing a variable."""
    def __init__(self, name: str, type_symbol: Optional[Symbol] = None):
        super().__init__(name)
        self.type_symbol = type_symbol

class FunctionSymbol(Symbol):
    """Symbol representing a function."""
    def __init__(self, name: str, params: List[VarSymbol] = None):
        super().__init__(name)
        self.params = params or []
        self.return_type = None  # PBL doesn't specify return types

# Symbol Table
class SymbolTable:
    """
    Symbol table for tracking symbols in the program.
    """
    def __init__(self):
        self._symbols: Dict[str, Symbol] = {}
        self._init_builtins()
    
    def _init_builtins(self):
        """Initialize built-in types."""
        self.insert(BuiltinTypeSymbol('INTEGER'))
        self.insert(BuiltinTypeSymbol('FLOAT'))
        self.insert(BuiltinTypeSymbol('STRING'))
        self.insert(BuiltinTypeSymbol('BOOLEAN'))
    
    def insert(self, symbol: Symbol) -> None:
        """Insert a symbol into the symbol table."""
        print(f"Insert: {symbol.name}")  # Debug logging
        self._symbols[symbol.name] = symbol
    
    def lookup(self, name: str) -> Optional[Symbol]:
        """Look up a symbol by name."""
        print(f"Lookup: {name}")  # Debug logging
        return self._symbols.get(name)
    
    def __str__(self) -> str:
        symtab_header = 'Symbol table contents'
        lines = ['\n', symtab_header, '_' * len(symtab_header)]
        for name, symbol in sorted(self._symbols.items()):
            lines.append(f'{name:>7}: {symbol}')
        return '\n'.join(lines)

# Semantic Analyzer
class SemanticAnalyzer:
    """
    Performs semantic analysis on the AST:
    1. Builds the symbol table
    2. Checks for semantic errors
    """
    def __init__(self):
        self.symtab = SymbolTable()
        self.errors = []
        self.current_function = None  # Track current function for RETURN checks
        self.inside_loop = False  # Track if we're inside a loop for NEXT/MOVEOUT checks
    
    def analyze(self, node: Node) -> None:
        """
        Analyze the AST starting from the given node.
        The main entry point for semantic analysis.
        """
        self.visit(node)
    
    def visit(self, node: Node) -> None:
        """Visit a node."""
        method_name = f'visit_{node.__class__.__name__}'
        visitor = getattr(self, method_name, self.generic_visit)
        visitor(node)
    
    def generic_visit(self, node: Node) -> None:
        """Default method for visiting a node."""
        # Simply a placeholder for nodes we don't explicitly handle
        pass
    
    def visit_Program(self, node: Program) -> None:
        """Visit a program node."""
        for statement in node.statements:
            self.visit(statement)
    
    def visit_Block(self, node: Block) -> None:
        """Visit a block node."""
        for statement in node.statements:
            self.visit(statement)
    
    def visit_VariableDeclaration(self, node: VariableDeclaration) -> None:
        """Visit a variable declaration node."""
        # Check for duplicate declaration
        if self.symtab.lookup(node.name) is not None:
            self.errors.append(f"Error: Duplicate identifier '{node.name}' found")
            return
        
        # Create a new symbol for the variable
        var_symbol = VarSymbol(node.name)
        self.symtab.insert(var_symbol)
        
        # Visit the initializer if it exists
        if node.initializer:
            self.visit(node.initializer)
    
    def visit_FunctionDeclaration(self, node: FunctionDeclaration) -> None:
        """Visit a function declaration node."""
        # Check for duplicate declaration
        if self.symtab.lookup(node.name) is not None:
            self.errors.append(f"Error: Duplicate identifier '{node.name}' found")
            return
        
        # Create parameter symbols
        param_symbols = []
        for param_name in node.parameters:
            # Check for duplicate parameter names
            if param_name in [param.name for param in param_symbols]:
                self.errors.append(f"Error: Duplicate parameter '{param_name}' in function '{node.name}'")
                continue
            
            param_symbol = VarSymbol(param_name)
            param_symbols.append(param_symbol)
            
            # Add parameters to symbol table
            self.symtab.insert(param_symbol)
        
        # Create a function symbol
        func_symbol = FunctionSymbol(node.name, param_symbols)
        self.symtab.insert(func_symbol)
        
        # Save the current function
        old_function = self.current_function
        self.current_function = func_symbol
        
        # Visit the function body
        self.visit(node.body)
        
        # Restore the current function
        self.current_function = old_function
    
    def visit_IfStatement(self, node: IfStatement) -> None:
        """Visit an if statement node."""
        self.visit(node.condition)
        self.visit(node.then_branch)
        
        for condition, branch in node.else_if_branches:
            self.visit(condition)
            self.visit(branch)
        
        if node.else_branch:
            self.visit(node.else_branch)
    
    def visit_LoopStatement(self, node: LoopStatement) -> None:
        """Visit a loop statement node."""
        # Create a variable symbol for the loop variable
        if self.symtab.lookup(node.var_name) is not None:
            self.errors.append(f"Error: Duplicate identifier '{node.var_name}' found")
        else:
            var_symbol = VarSymbol(node.var_name)
            self.symtab.insert(var_symbol)
        
        self.visit(node.start)
        self.visit(node.end)
        self.visit(node.step)
        
        # Set the loop flag
        old_inside_loop = self.inside_loop
        self.inside_loop = True
        
        # Visit the loop body
        self.visit(node.body)
        
        # Restore the loop flag
        self.inside_loop = old_inside_loop
    
    def visit_ReturnStatement(self, node: ReturnStatement) -> None:
        """Visit a return statement node."""
        # Check if we're inside a function
        if self.current_function is None:
            self.errors.append("Error: 'RETURN' statement outside of function")
        
        # Visit the return value if it exists
        if node.value:
            self.visit(node.value)
    
    def visit_NextStatement(self, node: NextStatement) -> None:
        """Visit a NEXT statement node."""
        # Check if we're inside a loop
        if not self.inside_loop:
            self.errors.append("Error: 'NEXT' statement outside of loop")
    
    def visit_MoveoutStatement(self, node: MoveoutStatement) -> None:
        """Visit a MOVEOUT statement node."""
        # Check if we're inside a loop
        if not self.inside_loop:
            self.errors.append("Error: 'MOVEOUT' statement outside of loop")
    
    def visit_PrintStatement(self, node: PrintStatement) -> None:
        """Visit a print statement node."""
        for expr in node.expressions:
            self.visit(expr)
    
    def visit_ReadStatement(self, node: ReadStatement) -> None:
        """Visit a READ statement node."""
        for target in node.targets:
            self.visit(target)
    
    def visit_BinaryExpression(self, node: BinaryExpression) -> None:
        """Visit a binary expression node."""
        self.visit(node.left)
        self.visit(node.right)
    
    def visit_UnaryExpression(self, node: UnaryExpression) -> None:
        """Visit a unary expression node."""
        self.visit(node.right)
    
    def visit_CallExpression(self, node: CallExpression) -> None:
        """Visit a function call expression node."""
        # Check if the function exists
        func_symbol = self.symtab.lookup(node.callee)
        if func_symbol is None:
            self.errors.append(f"Error: Undefined function '{node.callee}'")
        elif not isinstance(func_symbol, FunctionSymbol):
            self.errors.append(f"Error: '{node.callee}' is not a function")
        else:
            # Check number of arguments
            if len(node.arguments) != len(func_symbol.params):
                self.errors.append(
                    f"Error: Function '{node.callee}' called with {len(node.arguments)} "
                    f"argument(s) but expected {len(func_symbol.params)}"
                )
        
        # Visit the arguments
        for arg in node.arguments:
            self.visit(arg)
    
    def visit_ArrayLiteral(self, node: ArrayLiteral) -> None:
        """Visit an array literal node."""
        for element in node.elements:
            self.visit(element)
    
    def visit_ArrayAccess(self, node: ArrayAccess) -> None:
        """Visit an array access node."""
        self.visit(node.array)
        self.visit(node.index)
    
    def visit_Literal(self, node: Literal) -> None:
        """Visit a literal node."""
        # Nothing to do for literals
        pass
    
    def visit_Variable(self, node: Variable) -> None:
        """Visit a variable reference node."""
        # Check if the variable exists
        var_symbol = self.symtab.lookup(node.name)
        if var_symbol is None:
            self.errors.append(f"Error: Undefined variable '{node.name}'")

def analyze(ast: Node) -> List[str]:
    """
    Analyze the AST for semantic errors.
    Returns a list of error messages.
    """
    analyzer = SemanticAnalyzer()
    analyzer.analyze(ast)
    return analyzer.errors

# Example usage
if __name__ == "__main__":
    from pbl_parser import parse
    
    # Example 1: Correct program
    print("\nExample 1: Correct program")
    source_code1 = """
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

var num = 5
var result = factorial(num)
println "Factorial of", num, "=", result
"""
    
    ast1, parse_errors1 = parse(source_code1)
    if parse_errors1:
        print("Parsing errors:")
        for error in parse_errors1:
            print(f"  {error}")
    else:
        semantic_errors1 = analyze(ast1)
        if semantic_errors1:
            print("Semantic errors:")
            for error in semantic_errors1:
                print(f"  {error}")
        else:
            print("No semantic errors found!")
    
    # Example 2: Program with semantic errors
    print("\nExample 2: Program with semantic errors")
    source_code2 = """
fn test(x, x)  # Duplicate parameter
BEGIN
    RETURN y   # Undefined variable
END

RETURN 10      # RETURN outside function

LOOP var i = 1, 10, 1
BEGIN
    print i
END

NEXT           # NEXT outside loop

var x = 5
var x = 10     # Duplicate variable

println undefinedVar  # Undefined variable
"""
    
    ast2, parse_errors2 = parse(source_code2)
    if parse_errors2:
        print("Parsing errors:")
        for error in parse_errors2:
            print(f"  {error}")
    else:
        semantic_errors2 = analyze(ast2)
        if semantic_errors2:
            print("Semantic errors:")
            for error in semantic_errors2:
                print(f"  {error}")
        else:
            print("No semantic errors found!") 