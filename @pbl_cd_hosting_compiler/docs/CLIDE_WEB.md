# CLIDE Web - Custom Language IDE with JIT Support (Web Version)

This web-based application allows users to write, run, and debug programs written in PBL with real-time output, JIT compilation, and integrated documentation.

## Features

- **Code Editor** with syntax highlighting for PBL language
- **Documentation Panel** with language reference and examples
- **Output Console** for program output
- **Compiler Pipeline Visualization** (Lexer, Parser, Semantic, Codegen)
- **JIT Compilation Toggle** for comparing performance
- **Execution Time Display** to measure performance

## Requirements

- Python 3.6 or higher
- Flask 2.0 or higher
- llvmlite 0.36 or higher
- Modern web browser with JavaScript enabled

## Installation

1. Make sure you have Python 3 installed
2. Install the required packages:
   ```
   pip install -r requirements.txt
   ```

## Running the Application

1. Start the server using the provided script:
   ```
   ./run_clide_web.sh
   ```
   
   Or run directly with Python:
   ```
   python3 clide_web.py
   ```

2. Open your web browser and navigate to:
   ```
   http://localhost:5000
   ```

## Features

### Code Editor
- Syntax highlighting for PBL language
- Line numbers
- Auto-indentation
- Keyboard shortcuts (Ctrl+Enter to run code)

### Documentation
- Complete language reference
- Syntax examples
- Toggle visibility with the button in the panel header

### Output Console
- Display program output
- Show execution errors

### Compiler Pipeline
- Lexer: Shows tokenization of source code
- Parser: Shows abstract syntax tree (AST)
- Semantic: Will show semantic analysis in future versions
- Codegen: Shows generated code (Python or LLVM IR)

### JIT Compilation
- Toggle JIT compilation on/off
- Compare performance with execution time display

## Usage

1. Write PBL code in the editor
2. Click the "▶ Run" button to execute
3. View output in the console
4. Examine compiler pipeline stages in the tabs
5. Toggle JIT compilation to compare performance

## Keyboard Shortcuts

- `Ctrl+Enter`: Run code
- `Tab` / `Shift+Tab`: Indent/Unindent
- `Ctrl+Z` / `Ctrl+Shift+Z`: Undo/Redo

## Troubleshooting

If you encounter issues:

1. Check that all required packages are installed
2. Ensure port 5000 is available on your system
3. Check browser console for JavaScript errors
4. Check server output for Python errors

## License

This software is provided under the same license as the PBL compiler project. 