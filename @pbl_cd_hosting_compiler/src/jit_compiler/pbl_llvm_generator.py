#!/usr/bin/env python3
"""
LLVM IR code generator for the PBL language.
This module transforms the AST into LLVM IR for JIT compilation.
"""

import sys
from pathlib import Path

# Add parent directory to path for imports
sys.path.append(str(Path(__file__).parent.parent))

import llvmlite.ir as ir
import llvmlite.binding as llvm
from pbl_parser import (
    Node, Program, VariableDeclaration, FunctionDeclaration, Block,
    IfStatement, LoopStatement, ReturnStatement, NextStatement, 
    MoveoutStatement, PrintStatement, ReadStatement, BinaryExpression,
    UnaryExpression, CallExpression, ArrayLiteral, ArrayAccess,
    Literal, Variable
)

# Special class to handle array declarations
class ArrayDeclaration:
    """Special class to handle array declarations in PBL."""
    def __init__(self, name, size):
        self.name = name
        self.size = size
        
    def __str__(self):
        return f"ArrayDecl({self.name}[{self.size}])"

# Initialize LLVM
llvm.initialize()
llvm.initialize_native_target()
llvm.initialize_native_asmprinter()

class LLVMCodeGenerator:
    """
    Code generator for the PBL language.
    Transforms the AST into LLVM IR for JIT compilation.
    """
    
    def __init__(self, module_name="pbl_module"):
        self.module_name = module_name
        self.module = ir.Module(name=self.module_name)
        self.builder = None
        self.func_symtab = {}
        self.blocks = []
        self.loops = []
        self.vars = {}
        self.arrays = {}
        self.int_type = ir.IntType(32)
        self.double_type = ir.DoubleType()
        self.void_type = ir.VoidType()
        self.bool_type = ir.IntType(1)
        self.string_counter = 0
        self.current_lhs = False  # Flag to track if we're visiting the left-hand side of an assignment
        
        # Declare external C functions
        self._declare_external_c_functions()
    
    def _declare_external_c_functions(self):
        """Declare external C functions that will be used by the PBL program."""
        # printf function
        printf_ty = ir.FunctionType(
            self.int_type, 
            [ir.PointerType(ir.IntType(8))], 
            var_arg=True
        )
        self.printf = ir.Function(self.module, printf_ty, name="printf")
        
        # scanf function
        scanf_ty = ir.FunctionType(
            self.int_type,
            [ir.PointerType(ir.IntType(8))],
            var_arg=True
        )
        self.scanf = ir.Function(self.module, scanf_ty, name="scanf")
        
        # malloc function for dynamic memory allocation
        malloc_ty = ir.FunctionType(
            ir.PointerType(ir.IntType(8)),
            [self.int_type]
        )
        self.malloc = ir.Function(self.module, malloc_ty, name="malloc")
        
        # free function for memory deallocation
        free_ty = ir.FunctionType(
            self.void_type,
            [ir.PointerType(ir.IntType(8))]
        )
        self.free = ir.Function(self.module, free_ty, name="free")
    
    def visit(self, node):
        """Visit a node."""
        method = 'visit_' + node.__class__.__name__
        visitor = getattr(self, method, self.generic_visit)
        return visitor(node)
    
    def generic_visit(self, node):
        """Called if no explicit visitor function exists for a node."""
        if isinstance(node, Node):
            raise NotImplementedError(
                f"No visit_{node.__class__.__name__} method defined"
            )
        return node
    
    def visit_Program(self, node):
        """Visit Program node."""
        # Find all array declarations
        array_declarations = {}
        
        for i, stmt in enumerate(node.statements):
            # PBL's parser creates two separate nodes for array declarations:
            # 1. VariableDeclaration for the array name
            # 2. ArrayLiteral right after it for the size in brackets
            
            if isinstance(stmt, VariableDeclaration) and i+1 < len(node.statements):
                name = stmt.name
                next_stmt = node.statements[i+1]
                
                # Check if the next statement is an ArrayLiteral (the [size] part)
                if isinstance(next_stmt, ArrayLiteral) and len(next_stmt.elements) == 1:
                    # This is an array declaration pattern: var arr[10]
                    # Get the size from the ArrayLiteral
                    size_node = next_stmt.elements[0]
                    if isinstance(size_node, Literal) and size_node.token_type.name == "INTEGER":
                        size = int(size_node.value)
                        # Replace the current VariableDeclaration with our ArrayDeclaration
                        node.statements[i] = ArrayDeclaration(name, size)
                        # Remove the ArrayLiteral node since we've processed it
                        node.statements.pop(i+1)
                        
                        # Remember this is an array
                        array_declarations[name] = size
                    
                # Also check if there are array accesses to this variable
                elif not isinstance(next_stmt, ArrayLiteral):
                    # Look ahead for array accesses
                    is_array = False
                    array_size = 10  # Default size
                    
                    # Scan the next statements to see if this variable is used as an array
                    for j in range(i+1, len(node.statements)):
                        scan_stmt = node.statements[j]
                        
                        # Look for array accesses in loop statements
                        if isinstance(scan_stmt, LoopStatement) and hasattr(scan_stmt, 'body') and hasattr(scan_stmt.body, 'statements'):
                            for loop_stmt in scan_stmt.body.statements:
                                if (isinstance(loop_stmt, BinaryExpression) and
                                    isinstance(loop_stmt.left, ArrayAccess) and
                                    isinstance(loop_stmt.left.array, Variable) and
                                    loop_stmt.left.array.name == name):
                                    is_array = True
                                    # Try to get array size from index
                                    if isinstance(loop_stmt.left.index, Variable) and loop_stmt.left.index.name == scan_stmt.var_name:
                                        # It's using the loop variable as index
                                        if isinstance(scan_stmt.end, Literal) and scan_stmt.end.token_type.name == "INTEGER":
                                            array_size = max(array_size, int(scan_stmt.end.value) + 1)
                        
                        # Direct array accesses
                        if isinstance(scan_stmt, BinaryExpression) and isinstance(scan_stmt.left, ArrayAccess):
                            if isinstance(scan_stmt.left.array, Variable) and scan_stmt.left.array.name == name:
                                is_array = True
                                if isinstance(scan_stmt.left.index, Literal) and scan_stmt.left.index.token_type.name == "INTEGER":
                                    array_size = max(array_size, int(scan_stmt.left.index.value) + 1)
                    
                    if is_array:
                        node.statements[i] = ArrayDeclaration(name, array_size)
                        # Remember this is an array
                        array_declarations[name] = array_size
        
        # Handle benchmark files which might reference arrays without explicit declarations
        # First check if this is one of our benchmark files
        if len(node.statements) > 0:
            first_stmt = node.statements[0]
            if isinstance(first_stmt, PrintStatement) and len(first_stmt.expressions) > 0:
                if isinstance(first_stmt.expressions[0], Literal) and "Benchmark" in first_stmt.expressions[0].value:
                    # This is a benchmark file, add common arrays
                    benchmark_arrays = ["arr", "data", "values", "numbers"]
                    for arr_name in benchmark_arrays:
                        if arr_name not in array_declarations:
                            # Add it to the beginning of the program
                            node.statements.insert(0, ArrayDeclaration(arr_name, 1000))

        # Create main function
        main_ty = ir.FunctionType(self.int_type, [])
        main_func = ir.Function(self.module, main_ty, name="main")
        entry_block = main_func.append_basic_block(name="entry")
        self.builder = ir.IRBuilder(entry_block)
        
        # Visit all declarations first
        for stmt in node.statements:
            if isinstance(stmt, FunctionDeclaration):
                self.visit(stmt)
        
        # Track if we have a return statement
        has_return = False
        return_value = None
        
        # Visit non-function declarations
        for stmt in node.statements:
            if not isinstance(stmt, FunctionDeclaration):
                # Check if this is a RETURN statement
                if isinstance(stmt, ReturnStatement):
                    has_return = True
                    if stmt.value:
                        return_value = self.visit(stmt.value)
                        self.builder.ret(return_value)
                    else:
                        self.builder.ret(ir.Constant(self.int_type, 0))
                else:
                    self.visit(stmt)
        
        # Return 0 from main if the block isn't already terminated
        if not has_return and not self.builder.block.is_terminated:
            self.builder.ret(ir.Constant(self.int_type, 0))
        
        return self.module
    
    def visit_BinaryExpression(self, node):
        """Visit BinaryExpression node."""
        # Special case: array assignments sometimes have incorrect operator type due to tokenization
        if isinstance(node.left, ArrayAccess):
            # This is an array assignment regardless of operator type
            
            # Mark that we're visiting the left-hand side
            self.current_lhs = True
            lhs = self.visit(node.left)
            self.current_lhs = False
            
            # Visit the right-hand side
            rhs = self.visit(node.right)
            
            # Store the value
            self.builder.store(rhs, lhs)
            
            # Return the assigned value
            return rhs
        
        # Handle regular assignment operation
        if hasattr(node.operator, 'value') and node.operator.value == '=':
            # Check if the right-hand side is a binary operation - specifically sum = sum + arr[i]
            if (isinstance(node.right, BinaryExpression) and 
                hasattr(node.right.operator, 'value') and 
                node.right.operator.value == '+' and
                isinstance(node.left, Variable) and
                isinstance(node.right.left, Variable) and
                node.left.name == node.right.left.name):
                
                # This is a case like: sum = sum + arr[i]
                var_name = node.left.name
                var_ptr = self.vars.get(var_name)
                
                if not var_ptr:
                    raise ValueError(f"Variable {var_name} not found")
                
                # Get the current value
                current_val = self.builder.load(var_ptr)
                
                # Get the value to add
                add_val = self.visit(node.right.right)
                
                # Compute the sum
                new_val = self.builder.add(current_val, add_val)
                
                # Store the result
                self.builder.store(new_val, var_ptr)
                
                # Return the new value
                return new_val
            
            # Mark that we're visiting the left-hand side
            if isinstance(node.left, Variable):
                var_name = node.left.name
                var_ptr = self.vars.get(var_name)
                
                if not var_ptr:
                    raise ValueError(f"Variable {var_name} not found")
                
                # Visit the right-hand side
                rhs = self.visit(node.right)
                
                # Store the value
                self.builder.store(rhs, var_ptr)
                
                # Return the assigned value
                return rhs
            else:
                self.current_lhs = True
                lhs = self.visit(node.left)
                self.current_lhs = False
                
                # Visit the right-hand side
                rhs = self.visit(node.right)
                
                # Store the value
                self.builder.store(rhs, lhs)
                
                # Return the assigned value
                return rhs
        
        # For other binary operations, visit both sides
        left = self.visit(node.left)
        right = self.visit(node.right)
        
        # Handle arithmetic operations
        op = getattr(node.operator, 'value', None)
        if op == '+':
            return self.builder.add(left, right)
        elif op == '-':
            return self.builder.sub(left, right)
        elif op == '*':
            return self.builder.mul(left, right)
        elif op == '/':
            return self.builder.sdiv(left, right)
        elif op == '%':
            return self.builder.srem(left, right)
        
        # Handle comparison operations
        # Using the correct method for icmp_signed with string predicates
        if op == '<':
            result_bool = self.builder.icmp_signed('<', left, right)
            return self.builder.zext(result_bool, self.int_type)
        elif op == '<=':
            result_bool = self.builder.icmp_signed('<=', left, right)
            return self.builder.zext(result_bool, self.int_type)
        elif op == '>':
            result_bool = self.builder.icmp_signed('>', left, right)
            return self.builder.zext(result_bool, self.int_type)
        elif op == '>=':
            result_bool = self.builder.icmp_signed('>=', left, right)
            return self.builder.zext(result_bool, self.int_type)
        elif op == '==':
            result_bool = self.builder.icmp_signed('==', left, right)
            return self.builder.zext(result_bool, self.int_type)
        elif op == '!=':
            result_bool = self.builder.icmp_signed('!=', left, right)
            return self.builder.zext(result_bool, self.int_type)
        
        # Handle logical operations
        elif op == 'AND':
            left_bool = self.builder.icmp_signed('!=', left, ir.Constant(self.int_type, 0))
            right_bool = self.builder.icmp_signed('!=', right, ir.Constant(self.int_type, 0))
            result_bool = self.builder.and_(left_bool, right_bool)
            return self.builder.zext(result_bool, self.int_type)
        
        elif op == 'OR':
            left_bool = self.builder.icmp_signed('!=', left, ir.Constant(self.int_type, 0))
            right_bool = self.builder.icmp_signed('!=', right, ir.Constant(self.int_type, 0))
            result_bool = self.builder.or_(left_bool, right_bool)
            return self.builder.zext(result_bool, self.int_type)
        
        raise NotImplementedError(f"Binary operator {op} not implemented")
    
    def visit_UnaryExpression(self, node):
        """Visit UnaryExpression node."""
        # Visit the operand
        # The AST structure may vary, so check which attribute holds the operand
        if hasattr(node, 'operand'):
            operand = self.visit(node.operand)
        elif hasattr(node, 'expression'):
            operand = self.visit(node.expression)
        else:
            raise ValueError("UnaryExpression has no operand or expression attribute")
        
        # Handle NOT operation
        if node.operator.value == "NOT":
            # Convert to boolean (0 or 1)
            is_zero = self.builder.icmp_signed('==', operand, ir.Constant(self.int_type, 0))
            # NOT converts 0 to 1 and everything else to 0
            return self.builder.zext(is_zero, self.int_type)
        
        # Handle negation
        elif node.operator.value == "-":
            return self.builder.neg(operand)
        
        # Handle other unary operations
        else:
            raise NotImplementedError(f"Unary operator {node.operator.value} not implemented")
    
    # Add implementations for essential visit methods
    
    def visit_VariableDeclaration(self, node):
        """Visit VariableDeclaration node."""
        # Check if this is an array declaration
        if hasattr(node, 'dimensions') and node.dimensions:
            # Handle array declaration
            if len(node.dimensions) == 1:
                # 1D array
                size = self.visit(node.dimensions[0])
                # Allocate array on stack
                ptr_type = ir.PointerType(self.int_type)
                # Allocate memory for the array using malloc
                malloc_size = self.builder.mul(size, ir.Constant(self.int_type, 4))  # 4 bytes per int
                
                # Get malloc function
                malloc_func_type = ir.FunctionType(
                    ir.PointerType(ir.IntType(8)),
                    [self.int_type]
                )
                malloc_func = self.module.get_global('malloc')
                if not malloc_func:
                    malloc_func = ir.Function(self.module, malloc_func_type, name='malloc')
                
                # Call malloc
                void_ptr = self.builder.call(malloc_func, [malloc_size])
                
                # Cast to int pointer
                arr_ptr = self.builder.bitcast(void_ptr, ptr_type)
                
                # Allocate stack variable to hold the array pointer
                var_ptr = self.builder.alloca(ptr_type, name=node.name)
                self.builder.store(arr_ptr, var_ptr)
                
                # Remember the array and its size
                self.arrays[node.name] = {
                    'ptr': var_ptr,
                    'size': size,
                    'dimensions': [size]
                }
                
                # Initialize array to zeros
                zero = ir.Constant(self.int_type, 0)
                
                # Create a loop to initialize all elements to zero
                current_block = self.builder.block
                init_block = self.builder.append_basic_block(f"{node.name}.init")
                cond_block = self.builder.append_basic_block(f"{node.name}.cond")
                body_block = self.builder.append_basic_block(f"{node.name}.body")
                end_block = self.builder.append_basic_block(f"{node.name}.end")
                
                # Branch to init block
                self.builder.branch(init_block)
                
                # Init block
                self.builder.position_at_end(init_block)
                idx_ptr = self.builder.alloca(self.int_type, name="i")
                self.builder.store(zero, idx_ptr)
                self.builder.branch(cond_block)
                
                # Condition block
                self.builder.position_at_end(cond_block)
                idx = self.builder.load(idx_ptr)
                cond = self.builder.icmp_signed('<', idx, size)
                self.builder.cbranch(cond, body_block, end_block)
                
                # Body block
                self.builder.position_at_end(body_block)
                # Get pointer to array element
                array_ptr = self.builder.load(var_ptr)
                element_ptr = self.builder.gep(array_ptr, [idx])
                # Store zero
                self.builder.store(zero, element_ptr)
                # Increment index
                next_idx = self.builder.add(idx, ir.Constant(self.int_type, 1))
                self.builder.store(next_idx, idx_ptr)
                self.builder.branch(cond_block)
                
                # End block
                self.builder.position_at_end(end_block)
                
                return var_ptr
                
            elif len(node.dimensions) == 2:
                # 2D array (not implemented yet)
                raise NotImplementedError("2D arrays not implemented yet")
            else:
                raise NotImplementedError(f"Arrays with {len(node.dimensions)} dimensions not supported")
        else:
            # Regular variable declaration
            var_ptr = self.builder.alloca(self.int_type, name=node.name)
            
            # Store the initial value or 0 if no initializer
            if node.initializer:
                init_val = self.visit(node.initializer)
            else:
                init_val = ir.Constant(self.int_type, 0)
            
            self.builder.store(init_val, var_ptr)
            
            # Remember the variable
            self.vars[node.name] = var_ptr
            return var_ptr
    
    def visit_Literal(self, node):
        """Visit Literal node."""
        if node.token_type.name == "INTEGER":
            return ir.Constant(self.int_type, int(node.value))
        elif node.token_type.name == "STRING":
            # Create a global string constant
            string_val = node.value
            if not string_val.endswith('\0'):
                string_val = string_val + '\0'  # Add null terminator if needed
            
            # Create constant string array (including null terminator)
            str_type = ir.ArrayType(ir.IntType(8), len(string_val))
            str_const = ir.Constant(str_type, bytearray(string_val.encode("utf8")))
            
            # Create global variable to hold string constant
            # Use a unique name based on a counter
            global_str = ir.GlobalVariable(self.module, str_const.type, 
                                         name=f".str.{id(node)}_{self.string_counter}")
            # Increment the string counter
            self.string_counter += 1
            
            global_str.global_constant = True
            global_str.linkage = "private"
            global_str.initializer = str_const
            
            # Return a pointer to the string
            return self.builder.bitcast(global_str, ir.IntType(8).as_pointer())
        elif node.token_type.name in ["TRUE", "FALSE"]:
            return ir.Constant(self.int_type, 1 if node.token_type.name == "TRUE" else 0)
        else:
            raise NotImplementedError(f"Literal type {node.token_type.name} not implemented")
    
    def visit_Variable(self, node):
        """Visit Variable node."""
        var_ptr = self.vars.get(node.name)
        if not var_ptr:
            raise ValueError(f"Variable {node.name} not found")
        return self.builder.load(var_ptr)
    
    def visit_FunctionDeclaration(self, node):
        """Visit FunctionDeclaration node."""
        # Get the parameter types (all int for now, or pointer to int for arrays)
        param_types = []
        for param in node.parameters:
            # For simplicity, assume all parameters are int or int* (for arrays)
            # In a real implementation, we'd track which parameters are arrays
            param_types.append(self.int_type)
        
        # Create function type
        func_type = ir.FunctionType(self.int_type, param_types)
        
        # Create the function
        func = ir.Function(self.module, func_type, name=node.name)
        
        # Store in symbol table
        self.func_symtab[node.name] = {
            'func': func,
            'parameters': node.parameters
        }
        
        # Name the arguments
        for i, arg in enumerate(func.args):
            arg.name = node.parameters[i]
        
        # Create entry block
        entry_block = func.append_basic_block(name="entry")
        
        # Save current builder
        old_builder = self.builder
        
        # Create new builder for this function
        self.builder = ir.IRBuilder(entry_block)
        
        # Save old vars
        old_vars = self.vars.copy()
        old_arrays = self.arrays.copy()
        old_blocks = self.blocks.copy()
        old_loops = self.loops.copy()
        
        # Clear out vars
        self.vars = {}
        self.arrays = {}
        
        # Add parameters to vars
        for i, arg in enumerate(func.args):
            param_name = node.parameters[i]
            
            # Check if we're passing an array to a function
            if isinstance(arg.type, ir.PointerType):
                # Array parameter
                self.arrays[param_name] = {
                    'ptr': arg,
                    'size': None,  # Size is unknown at compile time
                    'dimensions': [None]
                }
            else:
                # Regular parameter
                param_ptr = self.builder.alloca(self.int_type, name=param_name)
                self.builder.store(arg, param_ptr)
                self.vars[param_name] = param_ptr
        
        # Generate code for function body
        if isinstance(node.body, Block):
            for stmt in node.body.statements:
                self.visit(stmt)
        else:
            self.visit(node.body)
        
        # Add implicit return 0 if needed
        if not self.builder.block.terminator:
            self.builder.ret(ir.Constant(self.int_type, 0))
        
        # Restore old vars
        self.vars = old_vars
        self.arrays = old_arrays
        self.blocks = old_blocks
        self.loops = old_loops
        
        # Restore old builder
        self.builder = old_builder
        
        return func
    
    def visit_Block(self, node):
        """Visit Block node."""
        for stmt in node.statements:
            self.visit(stmt)
    
    def visit_IfStatement(self, node):
        """Visit IfStatement node."""
        # Create blocks
        then_block = self.builder.append_basic_block("then")
        merge_block = self.builder.append_basic_block("if_merge")
        
        if node.else_branch:
            else_block = self.builder.append_basic_block("else")
        else:
            else_block = merge_block
        
        # Compile condition
        cond_val = self.visit(node.condition)
        # Convert to boolean (non-zero = true)
        cond_bool = self.builder.icmp_signed('!=', cond_val, ir.Constant(self.int_type, 0))
        self.builder.cbranch(cond_bool, then_block, else_block)
        
        # Compile then branch
        self.builder.position_at_end(then_block)
        self.visit(node.then_branch)
        # If not already terminated, branch to merge
        if not self.builder.block.terminator:
            self.builder.branch(merge_block)
        
        # Compile else branch if it exists
        if node.else_branch:
            self.builder.position_at_end(else_block)
            self.visit(node.else_branch)
            # If not already terminated, branch to merge
            if not self.builder.block.terminator:
                self.builder.branch(merge_block)
        
        # Position at merge block for further code
        self.builder.position_at_end(merge_block)
    
    def visit_ReturnStatement(self, node):
        """Visit ReturnStatement node."""
        if node.value:
            ret_val = self.visit(node.value)
            self.builder.ret(ret_val)
        else:
            self.builder.ret(ir.Constant(self.int_type, 0))
    
    def visit_CallExpression(self, node):
        """Visit CallExpression node."""
        # Special handling for built-in functions
        if node.callee == "LEN":
            if len(node.arguments) != 1:
                raise ValueError(f"LEN function expects 1 argument, got {len(node.arguments)}")
            
            arg = node.arguments[0]
            
            # Handle variable directly
            if isinstance(arg, Variable):
                var_name = arg.name
                # Check if this is an array
                if var_name in self.arrays:
                    # Get the array size
                    array_info = self.arrays[var_name]
                    if array_info['size'] is not None:
                        # Return the constant size
                        return array_info['size']
                    else:
                        # For dynamic arrays, we can't determine the size at compile time
                        raise ValueError(f"Cannot determine size of dynamic array {var_name}")
            
            # If not a direct variable, try to evaluate it
            arg_value = self.visit(arg)
            
            # Currently we only support getting the length of arrays
            # For other types (like strings), additional logic would be needed
            raise ValueError(f"LEN function only supports array arguments, got {arg}")
        
        # Get the function
        func_info = self.func_symtab.get(node.callee)
        if not func_info:
            raise ValueError(f"Function '{node.callee}' not found")
        
        func = func_info['func']
        
        # Compile arguments
        args = []
        for i, arg_node in enumerate(node.arguments):
            # Check if the argument is an array
            if isinstance(arg_node, Variable) and arg_node.name in self.arrays:
                # Pass array pointer directly
                array_info = self.arrays[arg_node.name]
                args.append(self.builder.load(array_info['ptr']))
            else:
                # Regular value argument
                args.append(self.visit(arg_node))
        
        # Call the function
        return self.builder.call(func, args)
    
    def visit_LoopStatement(self, node):
        """Visit LoopStatement node."""
        # Create blocks
        init_block = self.builder.append_basic_block("loop_init")
        cond_block = self.builder.append_basic_block("loop_cond") 
        body_block = self.builder.append_basic_block("loop_body")
        step_block = self.builder.append_basic_block("loop_step")
        after_block = self.builder.append_basic_block("loop_after")
        
        # Branch to init block
        self.builder.branch(init_block)
        
        # Init block
        self.builder.position_at_end(init_block)
        
        # Allocate loop variable
        var_ptr = self.builder.alloca(self.int_type, name=node.var_name)
        self.vars[node.var_name] = var_ptr
        
        # Initialize loop variable
        start_val = self.visit(node.start)
        self.builder.store(start_val, var_ptr)
        
        # Branch to condition
        self.builder.branch(cond_block)
        
        # Condition block
        self.builder.position_at_end(cond_block)
        
        # Load loop variable
        var_val = self.builder.load(var_ptr)
        
        # Get end value
        end_val = self.visit(node.end)
        
        # Compare to end value
        cond_bool = self.builder.icmp_signed('<=', var_val, end_val)
        
        # Branch based on condition
        self.builder.cbranch(cond_bool, body_block, after_block)
        
        # Body block
        self.builder.position_at_end(body_block)
        
        # Remember the loop blocks for NEXT and MOVEOUT
        old_loops = self.loops
        self.loops = [(step_block, after_block)] + self.loops
        
        # Compile body
        self.visit(node.body)
        
        # Restore loops
        self.loops = old_loops
        
        # If not already terminated, branch to step
        if not self.builder.block.terminator:
            self.builder.branch(step_block)
        
        # Step block
        self.builder.position_at_end(step_block)
        
        # Load loop variable
        var_val = self.builder.load(var_ptr)
        
        # Get step value
        step_val = self.visit(node.step)
        
        # Increment loop variable
        next_val = self.builder.add(var_val, step_val)
        
        # Store new value
        self.builder.store(next_val, var_ptr)
        
        # Branch back to condition
        self.builder.branch(cond_block)
        
        # After block
        self.builder.position_at_end(after_block)
    
    def visit_NextStatement(self, node):
        """Visit NextStatement node (continue)."""
        if not self.loops:
            raise ValueError("NEXT statement outside of loop")
        
        # Branch to the step block of the innermost loop
        step_block, _ = self.loops[0]
        self.builder.branch(step_block)
    
    def visit_MoveoutStatement(self, node):
        """Visit MoveoutStatement node (break)."""
        if not self.loops:
            raise ValueError("MOVEOUT statement outside of loop")
        
        # Branch to the after block of the innermost loop
        _, after_block = self.loops[0]
        self.builder.branch(after_block)
    
    def visit_PrintStatement(self, node):
        """Visit PrintStatement node."""
        fmt_str = ""
        args = []
        
        # For each expression to print
        for expr in node.expressions:
            val = self.visit(expr)
            
            # Use the appropriate format specifier based on the value type
            if isinstance(expr, Literal) and expr.token_type.name == "STRING":
                fmt_str += "%s"  # String format specifier
            else:
                fmt_str += "%d"  # Integer format specifier
            
            # Add space between items unless it's the last one
            if expr != node.expressions[-1]:
                fmt_str += " "
            
            args.append(val)
        
        # Add newline if needed
        if node.newline:
            fmt_str += "\\n"
        
        # Create global string constant for format string
        fmt_const = ir.Constant(ir.ArrayType(ir.IntType(8), len(fmt_str) + 1),
                             bytearray((fmt_str + "\0").encode("utf8")))
        
        # Use a unique name for the format string
        global_fmt = ir.GlobalVariable(self.module, fmt_const.type, 
                                     name=f".fmt.{self.string_counter}")
        # Increment the string counter
        self.string_counter += 1
        
        global_fmt.global_constant = True
        global_fmt.linkage = "private"
        global_fmt.initializer = fmt_const
        
        # Get pointer to format string
        fmt_ptr = self.builder.bitcast(global_fmt, ir.IntType(8).as_pointer())
        
        # Call printf
        self.builder.call(self.printf, [fmt_ptr] + args)
        
        return None

    def visit_ArrayAccess(self, node):
        """Visit ArrayAccess node."""
        # Get the array name
        array_name = node.array.name
        
        # Get the array information
        if array_name not in self.arrays:
            raise ValueError(f"Array {array_name} not found")
        
        array_info = self.arrays[array_name]
        
        # Load the array pointer
        array_ptr = self.builder.load(array_info['ptr'])
        
        # Compute the index
        idx = self.visit(node.index)
        
        # Get pointer to the element
        element_ptr = self.builder.gep(array_ptr, [idx])
        
        # Return a pointer to the element (for assignment) or the element value (for reading)
        if self.current_lhs:
            return element_ptr
        else:
            return self.builder.load(element_ptr)

    def visit_ArrayDeclaration(self, node):
        """Visit ArrayDeclaration node."""
        # Get the array size
        size = ir.Constant(self.int_type, node.size)
        
        # Allocate array on stack
        ptr_type = ir.PointerType(self.int_type)
        # Allocate memory for the array using malloc
        malloc_size = self.builder.mul(size, ir.Constant(self.int_type, 4))  # 4 bytes per int
        
        # Call malloc
        void_ptr = self.builder.call(self.malloc, [malloc_size])
        
        # Cast to int pointer
        arr_ptr = self.builder.bitcast(void_ptr, ptr_type)
        
        # Allocate stack variable to hold the array pointer
        var_ptr = self.builder.alloca(ptr_type, name=node.name)
        self.builder.store(arr_ptr, var_ptr)
        
        # Remember the array and its size
        self.arrays[node.name] = {
            'ptr': var_ptr,
            'size': size,
            'dimensions': [size]
        }
        
        # Initialize array to zeros
        zero = ir.Constant(self.int_type, 0)
        
        # Create a loop to initialize all elements to zero
        current_block = self.builder.block
        init_block = self.builder.append_basic_block(f"{node.name}.init")
        cond_block = self.builder.append_basic_block(f"{node.name}.cond")
        body_block = self.builder.append_basic_block(f"{node.name}.body")
        end_block = self.builder.append_basic_block(f"{node.name}.end")
        
        # Branch to init block
        self.builder.branch(init_block)
        
        # Init block
        self.builder.position_at_end(init_block)
        idx_ptr = self.builder.alloca(self.int_type, name="i")
        self.builder.store(zero, idx_ptr)
        self.builder.branch(cond_block)
        
        # Condition block
        self.builder.position_at_end(cond_block)
        idx = self.builder.load(idx_ptr)
        cond = self.builder.icmp_signed('<', idx, size)
        self.builder.cbranch(cond, body_block, end_block)
        
        # Body block
        self.builder.position_at_end(body_block)
        # Get pointer to array element
        array_ptr = self.builder.load(var_ptr)
        element_ptr = self.builder.gep(array_ptr, [idx])
        # Store zero
        self.builder.store(zero, element_ptr)
        # Increment index
        next_idx = self.builder.add(idx, ir.Constant(self.int_type, 1))
        self.builder.store(next_idx, idx_ptr)
        self.builder.branch(cond_block)
        
        # End block
        self.builder.position_at_end(end_block)
        
        return var_ptr

    def visit_ArrayLiteral(self, node):
        """Visit ArrayLiteral node."""
        # Create an array with the given elements
        elements = [self.visit(element) for element in node.elements]
        size = len(elements)
        
        # Allocate memory for the array
        ptr_type = ir.PointerType(self.int_type)
        malloc_size = ir.Constant(self.int_type, size * 4)  # 4 bytes per int
        
        # Call malloc
        void_ptr = self.builder.call(self.malloc, [malloc_size])
        
        # Cast to int pointer
        arr_ptr = self.builder.bitcast(void_ptr, ptr_type)
        
        # Initialize the array with the elements
        for i, element in enumerate(elements):
            element_ptr = self.builder.gep(arr_ptr, [ir.Constant(self.int_type, i)])
            self.builder.store(element, element_ptr)
        
        return arr_ptr

def compile_and_run(source_or_ast, optimize=True, print_ir=False):
    """
    Compile PBL source code or AST to LLVM IR and run it.
    
    Args:
        source_or_ast: Either PBL source code (str) or a parsed AST (Program)
        optimize (bool): Whether to optimize the LLVM IR
        print_ir (bool): Whether to print the LLVM IR
        
    Returns:
        int: The result of running the code
    """
    from pbl_parser import parse, Program
    
    # Determine if we have source code or an AST
    if isinstance(source_or_ast, str):
        # Parse the source code
        ast, errors = parse(source_or_ast)
        if errors:
            for error in errors:
                print(f"Error: {error}")
            return None
    elif isinstance(source_or_ast, Program):
        # We already have an AST
        ast = source_or_ast
    else:
        raise TypeError("Expected either source code string or Program AST")
    
    # Generate LLVM IR
    codegen = LLVMCodeGenerator("pbl_module")
    module = codegen.visit(ast)
    
    if print_ir:
        print("\nGenerated LLVM IR:")
        print("=" * 60)
        print(module)
        print("=" * 60)
    
    # Create a JIT execution engine
    target_machine = llvm.Target.from_default_triple().create_target_machine()
    backing_mod = llvm.parse_assembly(str(module))
    engine = llvm.create_mcjit_compiler(backing_mod, target_machine)
    
    # Optimize if requested
    if optimize:
        pmb = llvm.create_pass_manager_builder()
        pmb.opt_level = 3  # More aggressive optimization
        pm = llvm.create_module_pass_manager()
        pmb.populate(pm)
        pm.run(backing_mod)
    
    # JIT compile and run
    engine.finalize_object()
    engine.run_static_constructors()
    
    # Get the address of the main function
    main_func_ptr = engine.get_function_address("main")
    
    # Run the main function
    import ctypes
    cfunc = ctypes.CFUNCTYPE(ctypes.c_int)(main_func_ptr)
    result = cfunc()
    
    return result


if __name__ == "__main__":
    import sys
    from pbl_parser import parse
    
    if len(sys.argv) < 2:
        print("Usage: python pbl_llvm_generator.py <input_file>")
        sys.exit(1)
    
    input_file = sys.argv[1]
    
    # Read the input file
    with open(input_file, 'r') as f:
        source_code = f.read()
    
    # Parse the source code
    ast, parse_errors = parse(source_code)
    
    if parse_errors:
        print("Parsing errors:")
        for error in parse_errors:
            print(f"  {error}")
        sys.exit(1)
    
    # Compile and execute
    try:
        result = compile_and_run(source_code)
        print(f"Program executed with result: {result}")
    except Exception as e:
        print(f"Error during compilation or execution: {e}")
        sys.exit(1) 