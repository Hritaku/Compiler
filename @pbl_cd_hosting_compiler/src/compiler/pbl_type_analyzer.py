from typing import Dict, List, Optional, Set, Tuple, Union
from pbl_parser import (
    Node, Program, VariableDeclaration, FunctionDeclaration, Block,
    IfStatement, LoopStatement, ReturnStatement, NextStatement, 
    MoveoutStatement, PrintStatement, ReadStatement, BinaryExpression,
    UnaryExpression, CallExpression, ArrayLiteral, ArrayAccess,
    Literal, Variable, TokenType
)
from pbl_semantic_analyzer import Symbol, BuiltinTypeSymbol, VarSymbol, FunctionSymbol, SymbolTable, SemanticAnalyzer

# Type Classes
class Type:
    """Base class for all types."""
    def __init__(self, name: str):
        self.name = name
    
    def __str__(self):
        return self.name
    
    def __repr__(self):
        return f"<{self.__class__.__name__}(name='{self.name}')>"
    
    def __eq__(self, other):
        if isinstance(other, Type):
            return self.name == other.name
        return False

class PrimitiveType(Type):
    """Class for primitive types (INTEGER, FLOAT, STRING, BOOLEAN)."""
    pass

class ArrayType(Type):
    """Class for array types."""
    def __init__(self, element_type: Type, dimensions: int = 1):
        super().__init__(f"ARRAY({element_type})[{dimensions}]")
        self.element_type = element_type
        self.dimensions = dimensions
    
    def __eq__(self, other):
        if isinstance(other, ArrayType):
            return self.element_type == other.element_type and self.dimensions == other.dimensions
        return False

class FunctionType(Type):
    """Class for function types."""
    def __init__(self, param_types: List[Type], return_type: Optional[Type] = None):
        param_str = ", ".join(str(t) for t in param_types)
        ret_str = str(return_type) if return_type else "VOID"
        super().__init__(f"FUNCTION({param_str}) -> {ret_str}")
        self.param_types = param_types
        self.return_type = return_type
    
    def __eq__(self, other):
        if isinstance(other, FunctionType):
            if len(self.param_types) != len(other.param_types):
                return False
            for i in range(len(self.param_types)):
                if self.param_types[i] != other.param_types[i]:
                    return False
            return self.return_type == other.return_type
        return False

class TypeSymbol(Symbol):
    """Symbol representing a type."""
    def __init__(self, name: str, type_: Type):
        super().__init__(name)
        self.type = type_

# Enhanced Symbol Table with type information
class TypeSymbolTable(SymbolTable):
    """
    Symbol table that includes type information.
    """
    def __init__(self):
        super().__init__()
        self._init_builtin_types()
    
    def _init_builtin_types(self):
        """Initialize built-in types."""
        self.INTEGER_TYPE = PrimitiveType("INTEGER")
        self.FLOAT_TYPE = PrimitiveType("FLOAT")
        self.STRING_TYPE = PrimitiveType("STRING")
        self.BOOLEAN_TYPE = PrimitiveType("BOOLEAN")
        
        # Add type symbols to the table
        self.insert(TypeSymbol('INTEGER', self.INTEGER_TYPE))
        self.insert(TypeSymbol('FLOAT', self.FLOAT_TYPE))
        self.insert(TypeSymbol('STRING', self.STRING_TYPE))
        self.insert(TypeSymbol('BOOLEAN', self.BOOLEAN_TYPE))
    
    def get_type(self, name: str) -> Optional[Type]:
        """Get the type of a symbol by name."""
        symbol = self.lookup(name)
        if symbol is None:
            return None
        
        if isinstance(symbol, TypeSymbol):
            return symbol.type
        elif isinstance(symbol, VarSymbol) and symbol.type_symbol:
            return symbol.type_symbol
        
        return None

# Enhanced Semantic Analyzer with type checking
class TypeAnalyzer(SemanticAnalyzer):
    """
    Enhanced semantic analyzer that performs type inference and checking.
    """
    def __init__(self):
        # Replace the standard symbol table with our type-aware one
        self.symtab = TypeSymbolTable()
        self.errors = []
        self.current_function = None
        self.inside_loop = False
        
        # Track inferred types for expressions
        self.expr_types: Dict[Node, Type] = {}
    
    def visit_VariableDeclaration(self, node: VariableDeclaration) -> None:
        """Visit a variable declaration node with type inference."""
        # Check for duplicate declaration
        if self.symtab.lookup(node.name) is not None:
            self.errors.append(f"Error: Duplicate identifier '{node.name}' found")
            return
        
        # Infer type from initializer if present
        var_type = None
        if node.initializer:
            self.visit(node.initializer)
            var_type = self.expr_types.get(node.initializer)
        
        # Create a variable symbol with inferred type
        var_symbol = VarSymbol(node.name, var_type)
        self.symtab.insert(var_symbol)
        
        # Add diagnostic information
        if var_type:
            print(f"Type inference: Variable '{node.name}' has type '{var_type}'")
    
    def visit_FunctionDeclaration(self, node: FunctionDeclaration) -> None:
        """Visit a function declaration node with type tracking."""
        # Check for duplicate declaration
        if self.symtab.lookup(node.name) is not None:
            self.errors.append(f"Error: Duplicate identifier '{node.name}' found")
            return
        
        # Create parameter symbols with placeholders for types
        param_symbols = []
        param_types = []
        for param_name in node.parameters:
            # Check for duplicate parameter names
            if param_name in [param.name for param in param_symbols]:
                self.errors.append(f"Error: Duplicate parameter '{param_name}' in function '{node.name}'")
                continue
            
            # We don't have explicit parameter types in PBL, so use None for now
            param_symbol = VarSymbol(param_name, None)
            param_symbols.append(param_symbol)
            param_types.append(None)  # Will be inferred during function use
            
            # Add parameters to symbol table
            self.symtab.insert(param_symbol)
        
        # Create a function symbol
        func_symbol = FunctionSymbol(node.name, param_symbols)
        
        # Create a function type (with placeholder parameter types)
        func_type = FunctionType(param_types, None)  # Return type will be inferred
        
        # Attach the type to the function symbol
        func_symbol.type = func_type
        
        self.symtab.insert(func_symbol)
        
        # Save the current function
        old_function = self.current_function
        self.current_function = func_symbol
        
        # Visit the function body
        self.visit(node.body)
        
        # Try to infer return type from return statements
        return_type = self._infer_return_type(node.body)
        if return_type:
            func_type.return_type = return_type
            print(f"Type inference: Function '{node.name}' returns type '{return_type}'")
        
        # Restore the current function
        self.current_function = old_function
    
    def _infer_return_type(self, node: Block) -> Optional[Type]:
        """Infer the return type of a function from its return statements."""
        return_types = []
        
        # Helper function to collect return types
        def collect_return_types(node):
            if isinstance(node, ReturnStatement) and node.value:
                if node.value in self.expr_types:
                    return_types.append(self.expr_types[node.value])
            elif isinstance(node, Block):
                for stmt in node.statements:
                    collect_return_types(stmt)
            elif isinstance(node, IfStatement):
                collect_return_types(node.then_branch)
                for _, branch in node.else_if_branches:
                    collect_return_types(branch)
                if node.else_branch:
                    collect_return_types(node.else_branch)
            elif isinstance(node, LoopStatement):
                collect_return_types(node.body)
        
        collect_return_types(node)
        
        # If all return types are the same, use that type
        if return_types and all(t == return_types[0] for t in return_types):
            return return_types[0]
        elif return_types:
            # If different types, try to find a common type
            return self._find_common_type(return_types)
        
        return None
    
    def _find_common_type(self, types: List[Type]) -> Optional[Type]:
        """Find a common type that can represent all the given types."""
        if not types:
            return None
        
        # If all types are the same, return that type
        if all(t == types[0] for t in types):
            return types[0]
        
        # If mixture of INTEGER and FLOAT, use FLOAT
        if all(t in [self.symtab.INTEGER_TYPE, self.symtab.FLOAT_TYPE] for t in types):
            return self.symtab.FLOAT_TYPE
        
        # If mixture of different types, fall back to STRING (most flexible)
        if self.symtab.STRING_TYPE in types:
            return self.symtab.STRING_TYPE
        
        # Otherwise, no common type
        return None
    
    def visit_BinaryExpression(self, node: BinaryExpression) -> None:
        """Visit a binary expression with type inference."""
        self.visit(node.left)
        self.visit(node.right)
        
        left_type = self.expr_types.get(node.left)
        right_type = self.expr_types.get(node.right)
        
        if left_type is None or right_type is None:
            return  # Can't infer type if operands don't have types
        
        # Infer the result type based on the operator and operand types
        result_type = self._infer_binary_op_type(node.operator.type, left_type, right_type)
        
        if result_type:
            self.expr_types[node] = result_type
        else:
            self.errors.append(
                f"Error: Type mismatch in binary operation: {left_type} {node.operator.value} {right_type}"
            )
    
    def _infer_binary_op_type(self, op_type: TokenType, left_type: Type, right_type: Type) -> Optional[Type]:
        """Infer the result type of a binary operation."""
        # Numeric operations
        if op_type in [TokenType.PLUS, TokenType.MINUS, TokenType.MULTIPLY, TokenType.DIVIDE, TokenType.MODULO]:
            # String concatenation with +
            if op_type == TokenType.PLUS and (left_type == self.symtab.STRING_TYPE or right_type == self.symtab.STRING_TYPE):
                return self.symtab.STRING_TYPE
            
            # Numeric operations
            if left_type in [self.symtab.INTEGER_TYPE, self.symtab.FLOAT_TYPE] and \
               right_type in [self.symtab.INTEGER_TYPE, self.symtab.FLOAT_TYPE]:
                # If either operand is FLOAT, result is FLOAT
                if left_type == self.symtab.FLOAT_TYPE or right_type == self.symtab.FLOAT_TYPE:
                    return self.symtab.FLOAT_TYPE
                return self.symtab.INTEGER_TYPE
            
            return None  # Invalid operation
        
        # Comparison operations
        if op_type in [TokenType.EQUAL, TokenType.NOT_EQUAL]:
            # Can compare any types for equality
            return self.symtab.BOOLEAN_TYPE
        
        if op_type in [TokenType.LESS_THAN, TokenType.LESS_EQUAL, TokenType.GREATER_THAN, TokenType.GREATER_EQUAL]:
            # Can compare numbers and strings
            if (left_type in [self.symtab.INTEGER_TYPE, self.symtab.FLOAT_TYPE, self.symtab.STRING_TYPE] and
                right_type in [self.symtab.INTEGER_TYPE, self.symtab.FLOAT_TYPE, self.symtab.STRING_TYPE]):
                return self.symtab.BOOLEAN_TYPE
            
            return None  # Invalid comparison
        
        # Logical operations
        if op_type in [TokenType.AND, TokenType.OR, TokenType.XOR]:
            if left_type == self.symtab.BOOLEAN_TYPE and right_type == self.symtab.BOOLEAN_TYPE:
                return self.symtab.BOOLEAN_TYPE
            
            return None  # Invalid logical operation
        
        return None
    
    def visit_UnaryExpression(self, node: UnaryExpression) -> None:
        """Visit a unary expression with type inference."""
        self.visit(node.right)
        
        right_type = self.expr_types.get(node.right)
        
        if right_type is None:
            return  # Can't infer type if operand doesn't have a type
        
        # Infer the result type based on the operator and operand type
        result_type = None
        
        if node.operator.type == TokenType.MINUS:
            if right_type in [self.symtab.INTEGER_TYPE, self.symtab.FLOAT_TYPE]:
                result_type = right_type
        elif node.operator.type == TokenType.NOT:
            if right_type == self.symtab.BOOLEAN_TYPE:
                result_type = self.symtab.BOOLEAN_TYPE
        
        if result_type:
            self.expr_types[node] = result_type
        else:
            self.errors.append(
                f"Error: Type mismatch in unary operation: {node.operator.value} {right_type}"
            )
    
    def visit_Literal(self, node: Literal) -> None:
        """Visit a literal with type assignment."""
        # Assign type based on the token type
        if node.token_type == TokenType.INTEGER:
            self.expr_types[node] = self.symtab.INTEGER_TYPE
        elif node.token_type == TokenType.FLOAT:
            self.expr_types[node] = self.symtab.FLOAT_TYPE
        elif node.token_type == TokenType.STRING:
            self.expr_types[node] = self.symtab.STRING_TYPE
        elif node.token_type in [TokenType.TRUE, TokenType.FALSE]:
            self.expr_types[node] = self.symtab.BOOLEAN_TYPE
    
    def visit_Variable(self, node: Variable) -> None:
        """Visit a variable reference with type lookup."""
        var_symbol = self.symtab.lookup(node.name)
        
        if var_symbol is None:
            self.errors.append(f"Error: Undefined variable '{node.name}'")
            return
        
        if isinstance(var_symbol, VarSymbol):
            # Get the type from the symbol
            var_type = var_symbol.type_symbol
            if var_type:
                self.expr_types[node] = var_type
    
    def visit_ArrayLiteral(self, node: ArrayLiteral) -> None:
        """Visit an array literal with type inference."""
        # Visit each element to determine its type
        for element in node.elements:
            self.visit(element)
        
        # If the array is empty, can't infer element type
        if not node.elements:
            return
        
        # Try to find a common type for all elements
        element_types = [self.expr_types.get(element) for element in node.elements if element in self.expr_types]
        
        if element_types:
            common_type = self._find_common_type(element_types)
            if common_type:
                self.expr_types[node] = ArrayType(common_type)
    
    def visit_ArrayAccess(self, node: ArrayAccess) -> None:
        """Visit an array access with type inference."""
        self.visit(node.array)
        self.visit(node.index)
        
        array_type = self.expr_types.get(node.array)
        
        if array_type is None:
            return
        
        # Check if the array_type is actually an array
        if isinstance(array_type, ArrayType):
            # The type of an array access is the element type
            self.expr_types[node] = array_type.element_type
        else:
            self.errors.append(f"Error: Cannot index into non-array type '{array_type}'")
    
    def visit_CallExpression(self, node: CallExpression) -> None:
        """Visit a function call with type checking."""
        # Visit all arguments to determine their types
        for arg in node.arguments:
            self.visit(arg)
        
        # Look up the function
        func_symbol = self.symtab.lookup(node.callee)
        
        if func_symbol is None:
            self.errors.append(f"Error: Undefined function '{node.callee}'")
            return
        
        if not isinstance(func_symbol, FunctionSymbol):
            self.errors.append(f"Error: '{node.callee}' is not a function")
            return
        
        # Check number of arguments
        if len(node.arguments) != len(func_symbol.params):
            self.errors.append(
                f"Error: Function '{node.callee}' called with {len(node.arguments)} "
                f"argument(s) but expected {len(func_symbol.params)}"
            )
            return
        
        # Infer parameter types from argument types if not already inferred
        arg_types = [self.expr_types.get(arg) for arg in node.arguments]
        
        if all(arg_types) and hasattr(func_symbol, 'type') and isinstance(func_symbol.type, FunctionType):
            # Update parameter types if they haven't been set
            for i, arg_type in enumerate(arg_types):
                if i < len(func_symbol.type.param_types) and func_symbol.type.param_types[i] is None:
                    func_symbol.type.param_types[i] = arg_type
                    # Also update the parameter symbol
                    if i < len(func_symbol.params):
                        func_symbol.params[i].type_symbol = arg_type
        
        # Set the expression type to the function's return type
        if hasattr(func_symbol, 'type') and isinstance(func_symbol.type, FunctionType):
            if func_symbol.type.return_type:
                self.expr_types[node] = func_symbol.type.return_type
    
    def visit_IfStatement(self, node: IfStatement) -> None:
        """Visit an if statement with type checking."""
        self.visit(node.condition)
        
        # Check that the condition has boolean type
        condition_type = self.expr_types.get(node.condition)
        if condition_type and condition_type != self.symtab.BOOLEAN_TYPE:
            self.errors.append(f"Error: If condition must be a boolean, got '{condition_type}'")
        
        self.visit(node.then_branch)
        
        for condition, branch in node.else_if_branches:
            self.visit(condition)
            
            # Check that the condition has boolean type
            condition_type = self.expr_types.get(condition)
            if condition_type and condition_type != self.symtab.BOOLEAN_TYPE:
                self.errors.append(f"Error: Else-if condition must be a boolean, got '{condition_type}'")
            
            self.visit(branch)
        
        if node.else_branch:
            self.visit(node.else_branch)
    
    def visit_LoopStatement(self, node: LoopStatement) -> None:
        """Visit a loop statement with type checking."""
        # Create a variable symbol for the loop variable
        if self.symtab.lookup(node.var_name) is not None:
            self.errors.append(f"Error: Duplicate identifier '{node.var_name}' found")
        else:
            # For a loop variable, assume INTEGER type
            var_symbol = VarSymbol(node.var_name, self.symtab.INTEGER_TYPE)
            self.symtab.insert(var_symbol)
        
        # Visit range expressions
        self.visit(node.start)
        self.visit(node.end)
        self.visit(node.step)
        
        # Check that range values are numeric
        for expr, name in [(node.start, 'start'), (node.end, 'end'), (node.step, 'step')]:
            expr_type = self.expr_types.get(expr)
            if expr_type and expr_type not in [self.symtab.INTEGER_TYPE, self.symtab.FLOAT_TYPE]:
                self.errors.append(f"Error: Loop {name} value must be numeric, got '{expr_type}'")
        
        # Set the loop flag and visit the body
        old_inside_loop = self.inside_loop
        self.inside_loop = True
        
        self.visit(node.body)
        
        # Restore the loop flag
        self.inside_loop = old_inside_loop
    
    def visit_PrintStatement(self, node: PrintStatement) -> None:
        """Visit a print statement."""
        # Print statements can accept any type of expression
        for expr in node.expressions:
            self.visit(expr)
    
    def visit_ReadStatement(self, node: ReadStatement) -> None:
        """Visit a READ statement."""
        for target in node.targets:
            self.visit(target)
    
    def visit_ReturnStatement(self, node: ReturnStatement) -> None:
        """Visit a return statement with type checking."""
        # Check if we're inside a function
        if self.current_function is None:
            self.errors.append("Error: 'RETURN' statement outside of function")
            return
        
        # Visit the return value if it exists
        if node.value:
            self.visit(node.value)
            
            # Check return type consistency
            value_type = self.expr_types.get(node.value)
            
            if value_type and hasattr(self.current_function, 'type') and isinstance(self.current_function.type, FunctionType):
                if self.current_function.type.return_type is None:
                    # First return statement sets the function return type
                    self.current_function.type.return_type = value_type
                elif self.current_function.type.return_type != value_type:
                    self.errors.append(
                        f"Error: Inconsistent return type in function '{self.current_function.name}': "
                        f"expected '{self.current_function.type.return_type}', got '{value_type}'"
                    )

# Function to run type analysis
def analyze_types(ast: Node) -> Tuple[List[str], Dict[Node, Type]]:
    """
    Analyze the AST for type errors and infer types.
    Returns a tuple of (error_messages, inferred_types).
    """
    analyzer = TypeAnalyzer()
    analyzer.analyze(ast)
    return analyzer.errors, analyzer.expr_types

# Example usage
if __name__ == "__main__":
    from pbl_parser import parse
    
    # Example program with various type scenarios
    source_code = """
fn add(a, b)
BEGIN
    RETURN a + b
END

fn factorial(n)
BEGIN
    IF n <= 1
    BEGIN
        RETURN 1
    END
    ELSE
    BEGIN
        RETURN n * factorial(n - 1)
    END
END

var num = 5
var result = factorial(num)
var float_val = 3.14
var str_val = "Hello"
var bool_val = TRUE

var sum = add(num, float_val)
var invalid_sum = add(str_val, bool_val)  // Type error

var array = [1, 2, 3]
var mixed_array = [1, "two", 3.0]  // Mixed types
var first_element = array[0]

// Invalid operations
var invalid_op1 = num AND bool_val  // Type error
var invalid_op2 = "Hello" - "World"  // Type error

println "Result:", result
"""
    
    ast, parse_errors = parse(source_code)
    
    if parse_errors:
        print("Parsing errors:")
        for error in parse_errors:
            print(f"  {error}")
    else:
        print("Parsing successful!")
        
        # Run type analysis
        type_errors, inferred_types = analyze_types(ast)
        
        if type_errors:
            print("\nType errors:")
            for error in type_errors:
                print(f"  {error}")
        else:
            print("\nNo type errors found!")
        
        # Print symbol table with inferred types
        print("\nSymbol table with inferred types:")
        analyzer = TypeAnalyzer()
        analyzer.analyze(ast)
        print(analyzer.symtab) 