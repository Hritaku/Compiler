# PBL Language Compiler - Front-end Implementation

This project implements a compiler front-end (lexer, parser, and semantic analyzer) for the PBL (Programming Beginners Language) as specified in the language specification.

## Project Structure

- `Documentation.md` - Formal language specification
- `pbl_lexer.py` - Pygments-based syntax highlighter
- `pbl_compiler_lexer.py` - Standalone lexer for the compiler
- `pbl_parser.py` - Recursive descent parser
- `pbl_semantic_analyzer.py` - Semantic analyzer
- `pbl_type_analyzer.py` - Type inference and checking system
- `pbl_code_generator.py` - Python code generator
- `jit_compiler/` - LLVM-based JIT compiler implementation
- `test_lexer.py` - Test cases for the lexer
- `test_parser.py` - Test cases for the parser
- `test_semantic_analyzer.py` - Test cases for the semantic analyzer
- `test_type_analyzer.py` - Test cases for the type analyzer
- `test_code_generator.py` - Test cases for the code generator
- `history.md` - Development history

## Lexer Implementation

The lexer is implemented in two ways:

1. **Pygments-based Lexer** (`pbl_lexer.py`): Primarily for syntax highlighting purposes.
2. **Compiler Lexer** (`pbl_compiler_lexer.py`): A standalone lexer that generates tokens for use in a compiler.

### Compiler Lexer

The compiler lexer uses regular expressions to identify tokens in the source code. It:

- Identifies all language tokens (keywords, identifiers, literals, operators, etc.)
- Tracks line and column numbers for error reporting
- Handles multi-line comments
- Reports lexical errors with position information

#### TokenType Enumeration

The lexer defines an enumeration of token types to categorize each lexical element:

- Keywords (VAR, FN, BEGIN, END, etc.)
- Literals (INTEGER, FLOAT, STRING)
- Operators (PLUS, MINUS, MULTIPLY, etc.)
- Punctuation (LPAREN, RPAREN, COMMA, etc.)
- Other tokens (NEWLINE, EOF, ERROR)

#### Token Structure

Each token contains:
- Token type
- Lexeme value (the actual text)
- Line number
- Column number

## Parser Implementation

The parser is implemented as a recursive descent parser that follows the language grammar as specified in the documentation. It:

- Constructs an Abstract Syntax Tree (AST) from the tokens
- Validates the syntax according to the language grammar
- Reports syntax errors with detailed information
- Handles all language constructs (variables, functions, conditionals, loops, etc.)

### AST Node Classes

The parser defines a hierarchy of node classes to represent different language constructs:

- **Program**: Root node for a complete program
- **VariableDeclaration**: Node for variable declarations
- **FunctionDeclaration**: Node for function declarations
- **Block**: Node for code blocks (BEGIN/END)
- **IfStatement**: Node for conditional statements
- **LoopStatement**: Node for loop statements
- **Expressions**: Various expression types (binary, unary, function calls)
- And more...

### Parser Methods

The parser uses a set of mutually recursive methods to parse different language constructs:

- **declaration()**: Parses variable and function declarations
- **statement()**: Parses statements (if, loop, print, etc.)
- **expression()**: Parses expressions with correct operator precedence

## Semantic Analyzer Implementation

The semantic analyzer performs static semantic checks on the AST to catch errors that can't be detected during parsing. It:

- Builds a symbol table to track variables and functions
- Verifies that variables are declared before they are used
- Checks for duplicate declarations (variables, functions, parameters)
- Verifies that RETURN statements are only used inside functions
- Verifies that NEXT and MOVEOUT statements are only used inside loops
- Checks that function calls reference existing functions with the correct number of arguments

### Symbol Table

The symbol table manages symbols (identifiers) in the program:

- **BuiltinTypeSymbol**: Represents built-in types like INTEGER, FLOAT, etc.
- **VarSymbol**: Represents variables with their names and types
- **FunctionSymbol**: Represents functions with their names and parameters

### Semantic Checks

The semantic analyzer performs the following key checks:

1. **Declaration before use**: Variables and functions must be declared before they are used
2. **No duplicate declarations**: Variables, functions, and parameters must have unique names
3. **Contextual validity**: Certain statements (RETURN, NEXT, MOVEOUT) must be used in the appropriate context
4. **Function call validity**: Function calls must reference existing functions with the correct number of arguments

## Type Analyzer Implementation

The type analyzer extends the semantic analyzer to perform type inference and checking. It:

- Infers types for expressions, variables, and function returns
- Checks type compatibility in operations and assignments
- Reports type errors with detailed information
- Handles implicit type conversions where appropriate

### Type System

The type system includes:

- **PrimitiveType**: Represents basic types (INTEGER, FLOAT, STRING, BOOLEAN)
- **ArrayType**: Represents array types with element type and dimensions
- **FunctionType**: Represents function types with parameter and return types

### Type Inference

The type analyzer uses several strategies for type inference:

1. **Literal-based**: Infers types directly from literals (e.g., `5` is INTEGER, `"hello"` is STRING)
2. **Propagation**: Propagates types through expressions based on operator semantics
3. **Function-based**: Infers function parameter and return types from usage
4. **Context-based**: Uses context (e.g., conditions must be BOOLEAN)

### Type Checking

The type analyzer performs the following key checks:

1. **Operation compatibility**: Verifies that operands have compatible types for operations
2. **Assignment compatibility**: Verifies that assigned values match variable types
3. **Condition types**: Verifies that conditions in IF statements are boolean
4. **Return consistency**: Verifies that all return statements in a function have compatible types
5. **Array access validity**: Verifies that only array types can be indexed

## Code Generator Implementation

The code generator transforms the AST into executable Python code. It:

- Traverses the AST and generates equivalent Python code
- Handles all language constructs (variables, functions, control flow, etc.)
- Provides runtime support for PBL language features
- Generates self-contained, executable Python scripts

### Code Generation Process

1. **Program Structure**: Functions are generated first, followed by the main program code
2. **Runtime Support**: Includes helper functions for array operations, input/output, etc.
3. **Statement Translation**: Each statement type is translated to equivalent Python code
4. **Expression Evaluation**: Expressions are translated with proper operator precedence
5. **Control Flow**: If-statements, loops, and function calls are properly translated

### Special Handling

The code generator includes special handling for:

- **Array Operations**: Including array literals, accesses, and assignments
- **I/O Operations**: Proper translation of READ and print/println statements
- **Control Flow**: NEXT and MOVEOUT statements are translated to continue and break
- **Type Coercion**: Automatic type conversions where appropriate

## JIT Compiler Implementation

The JIT compiler uses LLVM (via llvmlite) to directly compile PBL code to machine code for efficient execution:

- Generates LLVM IR from the AST
- Uses LLVM optimization passes for performance
- Compiles and executes code at runtime

### Key Features

- **Performance**: Significantly faster than Python translation for compute-intensive tasks
- **LLVM Integration**: Leverages LLVM's powerful optimization capabilities
- **JIT Compilation**: Compiles code just before execution
- **Benchmarking**: Compare JIT compilation with Python translation

### Components

- **LLVM IR Generator**: Converts PBL AST to LLVM IR
- **JIT Execution Engine**: Compiles and executes LLVM IR
- **Benchmarking Tools**: Measures performance differences

### Usage

```bash
# Using the JIT compiler
./pbl-jit-compile additional_tests/jit_test.pbl

# Run with debug output
./pbl-jit-compile additional_tests/jit_test.pbl --debug

# Compare JIT vs Python performance
./pbl-jit-compile --benchmark
```

### Requirements

- Python 3.10 or newer
- llvmlite 0.44.0 or newer

### Installation

```bash
# Install llvmlite
pip install llvmlite
```

## Usage

### Using the Lexer

```python
from pbl_compiler_lexer import Lexer

# Create a lexer instance with source code
lexer = Lexer("var x = 10")

# Tokenize the source code
tokens = lexer.tokenize()

# Process tokens
for token in tokens:
    print(token)
```

### Using the Parser

```python
from pbl_parser import parse

source_code = """
fn add(a, b)
BEGIN
    RETURN a + b
END

var result = add(3, 4)
"""

# Parse the source code and get the AST
ast, errors = parse(source_code)

if errors:
    for error in errors:
        print(f"Error: {error}")
else:
    # Process the AST
    print(f"Program has {len(ast.statements)} statements")
```

### Using the Semantic Analyzer

```python
from pbl_parser import parse
from pbl_semantic_analyzer import analyze

source_code = """
fn add(a, b)
BEGIN
    RETURN a + b
END

var result = add(3, 4)
"""

# Parse the source code
ast, parse_errors = parse(source_code)

if parse_errors:
    for error in parse_errors:
        print(f"Parse error: {error}")
else:
    # Analyze the AST for semantic errors
    semantic_errors = analyze(ast)
    
    if semantic_errors:
        for error in semantic_errors:
            print(f"Semantic error: {error}")
    else:
        print("No semantic errors found!")
```

### Using the Type Analyzer

```python
from pbl_parser import parse
from pbl_type_analyzer import analyze_types

source_code = """
fn add(a, b)
BEGIN
    RETURN a + b
END

var x = 5
var y = 10
var result = add(x, y)  # Type inference: result is INTEGER
"""

# Parse the source code
ast, parse_errors = parse(source_code)

if parse_errors:
    for error in parse_errors:
        print(f"Parse error: {error}")
else:
    # Analyze the AST for type errors
    type_errors, inferred_types = analyze_types(ast)
    
    if type_errors:
        for error in type_errors:
            print(f"Type error: {error}")
    else:
        print("No type errors found!")
```

### Using the Code Generator

```python
from pbl_parser import parse
from pbl_code_generator import generate_code

source_code = """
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

var result = factorial(5)
println "Factorial of 5:", result
"""

# Parse the source code
ast, parse_errors = parse(source_code)

if parse_errors:
    for error in parse_errors:
        print(f"Parse error: {error}")
    exit(1)

# Generate code
output_file = "output.py"
generated_file = generate_code(ast, output_file)
print(f"Generated Python code saved to: {generated_file}")

# Execute the generated code
import subprocess
subprocess.run(["python3", generated_file])
```

## Testing

Run the test suites to verify lexer, parser, semantic analyzer, type analyzer, and code generator functionality:

```bash
python test_lexer.py
python test_parser.py
python test_semantic_analyzer.py
python test_type_analyzer.py
python test_code_generator.py
```

## Next Steps

Future development could include:
- Code optimization
- Machine code generation (already implemented with LLVM JIT)
- Interactive shell/REPL for the language
- Type specialization for the JIT compiler
- LLVM IR optimization passes

# CLIDE - Custom Language IDE with JIT Support

CLIDE is a graphical user interface for writing, running, and debugging programs written in the PBL programming language with JIT compilation support.

## Features

- **Code Editor**: Write PBL code with syntax highlighting
- **Documentation Panel**: Easily accessible language reference
- **Output Console**: View program output in real-time
- **Compiler Pipeline**: See intermediate representations at each stage
- **JIT Support**: Toggle between JIT and Python execution
- **Performance Tracking**: Compare execution times

## Requirements

- Python 3.6+
- PyQt5
- LLVM 10+
- llvmlite

## Installation

1. Install the required dependencies:

```bash
pip install PyQt5 llvmlite
```

2. Make sure LLVM is installed on your system:

- Ubuntu/Debian: `sudo apt-get install llvm-10-dev`
- macOS: `brew install llvm@10`
- Windows: Download from the LLVM website

3. Clone the repository:

```bash
git clone https://github.com/yourusername/pbl_compiler.git
cd pbl_compiler
```

## Usage

Run the GUI application:

```bash
python clide.py
```

### Writing PBL Code

1. Use the text editor to write your PBL code
2. Click the "Run" button to execute
3. View the output in the console
4. Use the tabs to see lexer tokens, parser AST, and generated code

### JIT Compilation

Toggle the "Use JIT" checkbox to switch between:
- JIT compilation (faster execution)
- Python code generation (for debugging)

The execution time will be displayed for performance comparison.

## Example PBL Programs

The documentation panel contains example programs, including:
- Factorial calculation
- Array manipulation
- Loop examples

## Project History

See [history.md](history.md) for a detailed development timeline.

## License

MIT 

## Running in WSL (Windows Subsystem for Linux)

If you're running in WSL and encounter the error `Could not load the Qt platform plugin "xcb"`, you have several options:

### Option 1: Set up X11 forwarding (Recommended)

1. Install VcXsrv on Windows:
   - Download from: https://sourceforge.net/projects/vcxsrv/
   - Run the installer with default options

2. Launch VcXsrv (XLaunch) on Windows:
   - Select "Multiple Windows" mode
   - Choose "Start no client"
   - In "Extra settings":
     - ✓ Check "Disable access control"
     - ✗ Make sure "Native opengl" is NOT checked
   - Click Next and Finish
   - Allow firewall access if prompted

3. Run our setup script in WSL:
   ```bash
   ./fix_gui.sh
   ```

4. Run CLIDE:
   ```bash
   ./run_clide.sh
   ```

Note: You'll need to run VcXsrv every time before using CLIDE in WSL.

### Option 2: Use alternative platform plugins

Try running with a different Qt platform plugin:

```bash
# Try with offscreen platform
./run_clide_wsl.sh

# Try with Wayland platform
./run_clide_wayland.sh
```

### Option 3: Use the command-line version

We've created a CLI version that works without a GUI:

```bash
# Run interactive CLI
./run_cli.sh

# List available examples
./run_cli.sh --list-examples

# Run a specific example
./run_cli.sh --example factorial

# Run with debug output
./run_cli.sh --example factorial --debug

# Run without JIT
./run_cli.sh --example factorial --no-jit
``` 