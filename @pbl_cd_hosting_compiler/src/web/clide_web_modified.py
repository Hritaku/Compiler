#!/usr/bin/env python3
"""
CLIDE Web - Custom Language IDE with JIT Support (Web Version)
This web application allows users to write, run, and debug programs written in PBL
with real-time output, JIT compilation, and integrated documentation.
"""

import sys
import os
import time
import json
import tempfile
import subprocess
import re
import io
from pathlib import Path
from flask import Flask, render_template, request, jsonify
from flask_cors import CORS

# Add parent directory to path for imports
sys.path.append(str(Path(__file__).parent))

# Import compiler components
from pbl_parser import parse
from pbl_code_generator import generate_code
from jit_compiler.pbl_jit import compile_and_execute_pbl

# Default boilerplate code that works consistently in both JIT and non-JIT modes
DEFAULT_CODE = """COMMENT Welcome to PBL Language with JIT compiler

println "Hello, World!"

COMMENT Simple arithmetic
var x = 10
var y = 20
var result = x + y
println "x + y =", result

COMMENT Create and initialize an array
var arr[5]
LOOP var i = 0, 4, 1
BEGIN
    arr[i] = i * 2
    println "arr[", i, "] =", arr[i]
END

COMMENT Return the sum
RETURN result
"""

app = Flask(__name__)
CORS(app)

# For capturing JIT compiler debug output
JIT_DEBUG_OUTPUT = []

@app.route('/')
def index():
    """Render the main CLIDE web interface."""
    return render_template('index.html', default_code=DEFAULT_CODE)

@app.route('/run', methods=['POST'])
def run_code():
    """Run PBL code and return results."""
    global JIT_DEBUG_OUTPUT
    JIT_DEBUG_OUTPUT = []
    
    # Get data from request
    data = request.json
    source_code = data.get('code', '')
    use_jit = data.get('use_jit', True)
    
    results = {
        'output': '',
        'lexer_output': '',
        'parser_output': '',
        'codegen_output': '',
        'execution_time': 0,
        'error': None,
        'llvm_ir': ''
    }
    
    try:
        # Start timing
        start_time = time.time()
        
        # Run lexer
        lexer_output = run_lexer(source_code)
        results['lexer_output'] = lexer_output
        
        # Run parser
        ast, parse_errors = parse(source_code)
        
        if parse_errors:
            # Show errors and stop
            results['parser_output'] = '\n'.join([f"Parser error: {error}" for error in parse_errors])
            results['error'] = "Parsing errors detected"
            return jsonify(results)
        
        # Store AST in a readable format
        results['parser_output'] = str(ast)
        
        # Extract the actual return value from the AST if available
        expected_return_value = extract_return_value(ast)
        
        # Run with JIT or Python
        if use_jit:
            # Run with JIT
            try:
                # Capture standard output to analyze
                old_stdout = sys.stdout
                stdout_capture = io.StringIO()
                sys.stdout = stdout_capture
                
                # Run the JIT compiler
                jit_result = compile_and_execute_pbl(source_code, debug=True)
                
                # Restore standard output and get the captured output
                sys.stdout = old_stdout
                captured_output = stdout_capture.getvalue()
                
                # Store in global debug output for IR extraction
                for line in captured_output.splitlines():
                    JIT_DEBUG_OUTPUT.append(line)
                
                # Format the output
                output_lines = ["=== Running with JIT ===\n"]
                
                # Process regular stdout (exclude JIT debug info)
                clean_output = []
                in_ir_section = False
                for line in JIT_DEBUG_OUTPUT:
                    if "Generated LLVM IR:" in line:
                        in_ir_section = True
                    elif in_ir_section and "=" * 10 in line:
                        in_ir_section = False
                    elif not in_ir_section and not any(x in line for x in [
                        "Parsing PBL", "Compiling and executing", "AST Structure", 
                        "JIT compilation", "Total time", "Processing", "Generating"
                    ]):
                        if "Output:" in line:
                            # Extract just the actual output
                            output_part = line.split("Output:", 1)[1].strip()
                            if output_part:
                                clean_output.append(output_part)
                        else:
                            clean_output.append(line)
                
                # Add captured stdout
                output_lines.extend(clean_output)
                
                # Add result at the end
                output_lines.append(f"\nResult: {jit_result}")
                results['output'] = "\n".join(output_lines)
                
                # Extract LLVM IR for codegen tab
                ir_code = extract_llvm_ir()
                results['codegen_output'] = ir_code if ir_code else "LLVM IR not captured."
                
            except Exception as e:
                results['error'] = f"JIT execution error: {str(e)}"
                results['output'] = f"Error: {str(e)}"
        else:
            # Run with Python
            try:
                # Generate temporary Python file
                with tempfile.NamedTemporaryFile(suffix='.py', delete=False) as temp:
                    temp_file = temp.name
                
                # Generate Python code
                generate_code(ast, temp_file)
                
                # Get generated code for the codegen tab
                with open(temp_file, 'r') as f:
                    python_code = f.read()
                    results['codegen_output'] = python_code
                
                # Modify the Python code to capture the return value
                python_code_with_capture = modify_python_for_return_capture(python_code)
                
                with open(temp_file, 'w') as f:
                    f.write(python_code_with_capture)
                
                # Run the generated code
                result = subprocess.run(["python3", temp_file], 
                                       capture_output=True, text=True, check=False)
                
                if result.returncode != 0:
                    results['error'] = f"Python execution error: {result.stderr}"
                    results['output'] = f"=== Running with Python ===\n\nError: {result.stderr}"
                else:
                    # Get stdout and the captured return value
                    stdout_lines = []
                    return_value = None
                    
                    for line in result.stdout.splitlines():
                        if line.startswith("__CLIDE_RETURN_VALUE:"):
                            return_value = line.replace("__CLIDE_RETURN_VALUE:", "").strip()
                        else:
                            stdout_lines.append(line)
                    
                    # Format output with the same format as JIT
                    formatted_output = "=== Running with Python ===\n\n"
                    formatted_output += "\n".join(stdout_lines)
                    
                    # Add the return value if available
                    if return_value:
                        formatted_output += f"\n\nResult: {return_value}"
                    
                    results['output'] = formatted_output
                
                # Clean up
                os.remove(temp_file)
                
            except Exception as e:
                results['error'] = f"Python execution error: {str(e)}"
                results['output'] = f"Error: {str(e)}"
        
        # Update execution time
        end_time = time.time()
        results['execution_time'] = round(end_time - start_time, 4)
        
    except Exception as e:
        results['error'] = f"Execution error: {str(e)}"
        results['output'] = f"Error: {str(e)}"
    
    return jsonify(results)

def run_lexer(source_code):
    """Run the lexer on the source code and return a simplified output."""
    lexer_output = []
    
    # Simple approximation to show tokens
    lines = source_code.split("\n")
    for i, line in enumerate(lines):
        if line.strip():
            tokens = line.strip().split()
            lexer_output.append(f"Line {i+1}: {tokens}")
    
    return '\n'.join(lexer_output)

def extract_llvm_ir():
    """Extract LLVM IR from the captured debug output."""
    global JIT_DEBUG_OUTPUT
    
    # Find the LLVM IR section
    ir_start_idx = -1
    ir_end_idx = -1
    
    for i, line in enumerate(JIT_DEBUG_OUTPUT):
        if "Generated LLVM IR:" in line:
            ir_start_idx = i + 1
        elif ir_start_idx != -1 and "=" * 10 in line:
            ir_end_idx = i
            break
    
    if ir_start_idx != -1 and ir_end_idx != -1:
        return "\n".join(JIT_DEBUG_OUTPUT[ir_start_idx:ir_end_idx])
    
    # Fallback to regex search through all output
    all_output = "\n".join(JIT_DEBUG_OUTPUT)
    ir_match = re.search(r"Generated LLVM IR:.*?\n(.*?)={10,}", all_output, re.DOTALL)
    if ir_match:
        return ir_match.group(1).strip()
    
    return None

def extract_return_value(ast):
    """Extract the return value from the AST if it's a simple variable or literal."""
    if not ast or not hasattr(ast, 'statements'):
        return None
    
    for stmt in ast.statements:
        if hasattr(stmt, '__class__') and stmt.__class__.__name__ == 'ReturnStatement':
            # If return value is a variable name
            if hasattr(stmt, 'value') and hasattr(stmt.value, '__class__'):
                if stmt.value.__class__.__name__ == 'Variable':
                    var_name = getattr(stmt.value, 'name', None)
                    # Find variable declaration
                    for decl in ast.statements:
                        if (hasattr(decl, '__class__') and 
                            decl.__class__.__name__ == 'VariableDeclaration' and
                            hasattr(decl, 'name') and decl.name == var_name):
                            if (hasattr(decl, 'initializer') and 
                                hasattr(decl.initializer, '__class__')):
                                if decl.initializer.__class__.__name__ == 'Literal':
                                    return getattr(decl.initializer, 'value', None)
                                elif (decl.initializer.__class__.__name__ == 'BinaryExpression' and
                                     hasattr(decl.initializer, 'left') and
                                     hasattr(decl.initializer, 'right') and
                                     hasattr(decl.initializer, 'operator')):
                                    # Simple binary expression with literals
                                    if (hasattr(decl.initializer.left, '__class__') and
                                        decl.initializer.left.__class__.__name__ == 'Variable' and
                                        hasattr(decl.initializer.right, '__class__') and
                                        decl.initializer.right.__class__.__name__ == 'Variable'):
                                        # Find the values of these variables
                                        left_var = getattr(decl.initializer.left, 'name', None)
                                        right_var = getattr(decl.initializer.right, 'name', None)
                                        left_val = extract_variable_value(ast, left_var)
                                        right_val = extract_variable_value(ast, right_var)
                                        
                                        # Calculate if both values are available
                                        if left_val is not None and right_val is not None:
                                            operator = getattr(decl.initializer, 'operator', None)
                                            if operator == '+':
                                                return left_val + right_val
                                            elif operator == '-':
                                                return left_val - right_val
                                            elif operator == '*':
                                                return left_val * right_val
                                            elif operator == '/':
                                                return left_val / right_val
                elif stmt.value.__class__.__name__ == 'Literal':
                    return getattr(stmt.value, 'value', None)
            break
    
    return None

def extract_variable_value(ast, var_name):
    """Extract a variable's literal value from the AST."""
    for stmt in ast.statements:
        if (hasattr(stmt, '__class__') and 
            stmt.__class__.__name__ == 'VariableDeclaration' and
            hasattr(stmt, 'name') and stmt.name == var_name and
            hasattr(stmt, 'initializer') and 
            hasattr(stmt.initializer, '__class__')):
            if stmt.initializer.__class__.__name__ == 'Literal':
                try:
                    return int(getattr(stmt.initializer, 'value', 0))
                except:
                    return getattr(stmt.initializer, 'value', None)
    return None

def modify_python_for_return_capture(code):
    """Modify generated Python code to capture and print the return value."""
    lines = code.splitlines()
    modified_lines = []
    
    # Find the main function
    in_main = False
    for line in lines:
        modified_lines.append(line)
        
        if "if __name__ == '__main__':" in line:
            in_main = True
        
        # Add return value capture after the main code executes
        if in_main and line.strip().startswith("result = "):
            indent = line[:line.find("result")]
            modified_lines.append(f"{indent}print(f\"__CLIDE_RETURN_VALUE:{{result}}\")")
    
    return "\n".join(modified_lines)

@app.route('/docs')
def get_documentation():
    """Return documentation content."""
    docs_html = get_documentation_html()
    return jsonify({'docs': docs_html})

def get_documentation_html():
    """Generate HTML documentation for the PBL language."""
    return """
    <h1>PBL Language Documentation</h1>
    
    <h2>Basic Syntax</h2>
    <p>PBL is a simple language with C-like syntax.</p>
    
    <h3>Keywords</h3>
    <ul>
        <li><code>var</code> - Declare a variable</li>
        <li><code>fn</code> - Define a function</li>
        <li><code>BEGIN</code> - Start a block</li>
        <li><code>END</code> - End a block</li>
        <li><code>IF</code> - Conditional statement</li>
        <li><code>ELSE</code> - Alternative condition</li>
        <li><code>LOOP</code> - Loop statement</li>
        <li><code>RETURN</code> - Return from function</li>
        <li><code>NEXT</code> - Continue to next iteration</li>
        <li><code>MOVEOUT</code> - Break out of loop</li>
        <li><code>COMMENT</code> - Single-line comment</li>
    </ul>
    
    <h3>Variable Declaration</h3>
    <pre>var name = value</pre>
    
    <h3>Arrays</h3>
    <pre>var arr[size]</pre>
    
    <h3>Function Declaration</h3>
    <pre>fn name(param1, param2)
BEGIN
    RETURN value
END</pre>
    
    <h3>Loops</h3>
    <pre>LOOP var i = start, end, step
BEGIN
    body
END</pre>
    
    <h3>Conditional Statements</h3>
    <pre>IF condition
BEGIN
    then_branch
END
ELSE
BEGIN
    else_branch
END</pre>
    
    <h2>Examples</h2>
    
    <h3>Factorial Function</h3>
    <pre>fn factorial(n)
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

println factorial(5)  COMMENT Prints 120</pre>
    
    <h3>Array Example</h3>
    <pre>var arr[10]

LOOP var i = 0, 9, 1
BEGIN
    arr[i] = i * 2
END

LOOP var i = 0, 9, 1
BEGIN
    println arr[i]
END</pre>
    
    <h2>JIT Compilation</h2>
    <p>The JIT compiler translates PBL code to LLVM IR and executes it natively, 
    providing significant performance benefits for computation-heavy code.</p>
    <p>Benefits of JIT compilation:</p>
    <ul>
        <li>5-10x faster execution for recursive functions</li>
        <li>Efficient handling of loops and math operations</li>
        <li>Native execution speed</li>
    </ul>
    """

if __name__ == '__main__':
    # Ensure static and templates directories exist
    os.makedirs('static/js', exist_ok=True)
    os.makedirs('static/css', exist_ok=True)
    os.makedirs('templates', exist_ok=True)
    
    # Update history.md
    with open('history.md', 'a') as f:
        f.write("\n## " + time.strftime("%Y-%m-%d") + ": Web Interface Refinements\n")
        f.write("- Fixed documentation panel collapse functionality\n")
        f.write("- Improved output consistency between JIT and non-JIT modes\n")
        f.write("- Updated default code example to work consistently across modes\n")
        f.write("- Enhanced JIT output filtering to match Python output format\n")
    
    # Run the app
    app.run(debug=True, host='0.0.0.0', port=5050) 