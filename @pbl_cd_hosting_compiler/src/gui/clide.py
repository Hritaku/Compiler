#!/usr/bin/env python3
"""
CLIDE - Custom Language IDE with JIT Support
This GUI application allows users to write, run, and debug programs written in PBL
with real-time output, JIT compilation, and integrated documentation.
"""

import sys
import os
import time
import tempfile
import subprocess
from pathlib import Path
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                           QHBoxLayout, QTextEdit, QLabel, QPushButton, 
                           QTabWidget, QCheckBox, QSplitter, QGroupBox,
                           QScrollArea)
from PyQt5.QtGui import QFont, QColor, QTextCharFormat, QSyntaxHighlighter
from PyQt5.QtCore import Qt, QRegExp

# Add parent directory to path for imports
sys.path.append(str(Path(__file__).parent))

# Import compiler components
from pbl_parser import parse
from pbl_code_generator import generate_code
from jit_compiler.pbl_jit import compile_and_execute_pbl

# Default boilerplate code
DEFAULT_CODE = """COMMENT Welcome to PBL Language with JIT compiler

println "Hello, World!"

COMMENT Simple arithmetic
var x = 10
var y = 20
var z = x + y
println "x =", x
println "y =", y
println "z = x + y =", z

COMMENT Return the result
RETURN z
"""

class PBLSyntaxHighlighter(QSyntaxHighlighter):
    """Syntax highlighter for the PBL language."""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        
        # Keyword format
        self.keyword_format = QTextCharFormat()
        self.keyword_format.setForeground(QColor("#0000FF"))
        self.keyword_format.setFontWeight(QFont.Bold)
        
        # Comment format
        self.comment_format = QTextCharFormat()
        self.comment_format.setForeground(QColor("#008000"))
        self.comment_format.setFontItalic(True)
        
        # String format
        self.string_format = QTextCharFormat()
        self.string_format.setForeground(QColor("#A31515"))
        
        # Function format
        self.function_format = QTextCharFormat()
        self.function_format.setForeground(QColor("#795E26"))
        self.function_format.setFontWeight(QFont.Bold)
        
        # Highlight rules as a list of (QRegExp, format) tuples
        self.highlighting_rules = []
        
        # Keywords
        keywords = [
            "var", "fn", "BEGIN", "END", "IF", "ELSE", "LOOP",
            "RETURN", "NEXT", "MOVEOUT", "println", "print"
        ]
        
        for word in keywords:
            pattern = r'\b' + word + r'\b'
            self.highlighting_rules.append((QRegExp(pattern), self.keyword_format))
        
        # Comments
        self.highlighting_rules.append((QRegExp(r'COMMENT.*$'), self.comment_format))
        
        # Strings
        self.highlighting_rules.append((QRegExp(r'".*?"'), self.string_format))
        
        # Functions
        self.highlighting_rules.append((QRegExp(r'\bfn\s+(\w+)'), self.function_format))
    
    def highlightBlock(self, text):
        """Apply syntax highlighting to the given block of text."""
        for pattern, format in self.highlighting_rules:
            expression = QRegExp(pattern)
            index = expression.indexIn(text)
            while index >= 0:
                length = expression.matchedLength()
                self.setFormat(index, length, format)
                index = expression.indexIn(text, index + length)

class CLIDEApp(QMainWindow):
    """Main window for the Custom Language IDE."""
    
    def __init__(self):
        super().__init__()
        
        self.initUI()
    
    def initUI(self):
        """Initialize the user interface."""
        self.setWindowTitle("CLIDE - Custom Language IDE with JIT")
        self.setGeometry(100, 100, 1200, 800)
        
        # Create central widget and main layout
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout(central_widget)
        
        # Create top bar with controls
        top_bar = QWidget()
        top_layout = QHBoxLayout(top_bar)
        top_layout.setContentsMargins(0, 0, 0, 0)
        
        # Run button
        self.run_button = QPushButton("▶ Run")
        self.run_button.clicked.connect(self.run_code)
        top_layout.addWidget(self.run_button)
        
        # Clear output button
        self.clear_output_button = QPushButton("Clear Output")
        self.clear_output_button.clicked.connect(self.clear_output)
        top_layout.addWidget(self.clear_output_button)
        
        # Reset code button
        self.reset_button = QPushButton("Reset Code")
        self.reset_button.clicked.connect(self.reset_code)
        top_layout.addWidget(self.reset_button)
        
        # JIT checkbox
        self.jit_checkbox = QCheckBox("Use JIT")
        self.jit_checkbox.setChecked(True)
        top_layout.addWidget(self.jit_checkbox)
        
        # Execution time label
        self.exec_time_label = QLabel("Execution Time: 0.00s")
        top_layout.addWidget(self.exec_time_label)
        
        # Add top bar to main layout
        main_layout.addWidget(top_bar)
        
        # Create splitter for main content area
        main_splitter = QSplitter(Qt.Horizontal)
        
        # Left column (editor and docs)
        left_column = QWidget()
        left_layout = QVBoxLayout(left_column)
        left_layout.setContentsMargins(0, 0, 0, 0)
        
        # Text editor
        self.editor = QTextEdit()
        self.editor.setFont(QFont("Courier New", 10))
        self.editor.setText(DEFAULT_CODE)
        
        # Add syntax highlighting
        self.highlighter = PBLSyntaxHighlighter(self.editor.document())
        
        # Create a group box for the editor
        editor_group = QGroupBox("Code Editor")
        editor_layout = QVBoxLayout(editor_group)
        editor_layout.addWidget(self.editor)
        
        left_layout.addWidget(editor_group)
        
        # Documentation panel (collapsible)
        self.docs_group = QGroupBox("Documentation")
        self.docs_group.setCheckable(True)
        self.docs_group.setChecked(True)
        docs_layout = QVBoxLayout(self.docs_group)
        
        # Create scrollable documentation text
        docs_scroll = QScrollArea()
        docs_scroll.setWidgetResizable(True)
        docs_content = QWidget()
        docs_scroll.setWidget(docs_content)
        docs_content_layout = QVBoxLayout(docs_content)
        
        # Documentation text
        self.docs_text = QTextEdit()
        self.docs_text.setReadOnly(True)
        self.docs_text.setHtml(self.get_documentation_html())
        docs_content_layout.addWidget(self.docs_text)
        
        docs_layout.addWidget(docs_scroll)
        left_layout.addWidget(self.docs_group)
        
        # Right column (output and tabs)
        right_column = QWidget()
        right_layout = QVBoxLayout(right_column)
        right_layout.setContentsMargins(0, 0, 0, 0)
        
        # Output console
        output_group = QGroupBox("Output Console")
        output_layout = QVBoxLayout(output_group)
        
        self.output_console = QTextEdit()
        self.output_console.setReadOnly(True)
        self.output_console.setFont(QFont("Courier New", 10))
        output_layout.addWidget(self.output_console)
        
        right_layout.addWidget(output_group)
        
        # Compiler pipeline tabs
        self.pipeline_tabs = QTabWidget()
        
        # Lexer tab
        self.lexer_output = QTextEdit()
        self.lexer_output.setReadOnly(True)
        self.pipeline_tabs.addTab(self.lexer_output, "Lexer")
        
        # Parser tab
        self.parser_output = QTextEdit()
        self.parser_output.setReadOnly(True)
        self.pipeline_tabs.addTab(self.parser_output, "Parser")
        
        # Semantic tab
        self.semantic_output = QTextEdit()
        self.semantic_output.setReadOnly(True)
        self.pipeline_tabs.addTab(self.semantic_output, "Semantic")
        
        # Codegen tab
        self.codegen_output = QTextEdit()
        self.codegen_output.setReadOnly(True)
        self.pipeline_tabs.addTab(self.codegen_output, "Codegen")
        
        right_layout.addWidget(self.pipeline_tabs)
        
        # Add columns to splitter
        main_splitter.addWidget(left_column)
        main_splitter.addWidget(right_column)
        
        # Set initial sizes (60% / 40%)
        main_splitter.setSizes([600, 400])
        
        # Add splitter to main layout
        main_layout.addWidget(main_splitter)
    
    def get_documentation_html(self):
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
    
    def run_code(self):
        """Run the code in the editor."""
        # Clear previous output
        self.clear_output()
        
        # Get source code
        source_code = self.editor.toPlainText()
        
        # Start timing
        start_time = time.time()
        
        # Tokenize (Lexer)
        tokens = self.run_lexer(source_code)
        
        # Parse (Parser)
        ast, parse_errors = self.run_parser(source_code)
        
        if parse_errors:
            # Show errors and stop
            self.output_console.append("Parsing errors detected. See Parser tab for details.")
            return
        
        # Run code with or without JIT
        use_jit = self.jit_checkbox.isChecked()
        
        if use_jit:
            self.output_console.append("=== Running with JIT ===\n")
            self.run_with_jit(source_code)
        else:
            self.output_console.append("=== Running with Python ===\n")
            self.run_with_python(source_code, ast)
        
        # Update execution time
        end_time = time.time()
        exec_time = end_time - start_time
        self.exec_time_label.setText(f"Execution Time: {exec_time:.4f}s")
    
    def run_lexer(self, source_code):
        """Run the lexer on the source code."""
        # This is a placeholder for actual lexer output
        self.lexer_output.clear()
        self.lexer_output.append("Lexer output:\n")
        
        # Just a simple approximation to show tokens
        lines = source_code.split("\n")
        for i, line in enumerate(lines):
            if line.strip():
                tokens = line.strip().split()
                self.lexer_output.append(f"Line {i+1}: {tokens}")
        
        return "Tokens processed"
    
    def run_parser(self, source_code):
        """Run the parser on the source code."""
        ast, errors = parse(source_code)
        
        self.parser_output.clear()
        
        if errors:
            self.parser_output.append("Parser errors:\n")
            for error in errors:
                self.parser_output.append(f"  {error}")
        else:
            self.parser_output.append("Parser output (AST):\n")
            self.parser_output.append(str(ast))
        
        return ast, errors
    
    def run_with_jit(self, source_code):
        """Run the code using JIT compilation."""
        try:
            # Capture JIT output
            result = compile_and_execute_pbl(source_code, debug=True)
            
            # Display result
            self.output_console.append(f"\nResult: {result}")
            
            # Show IR in codegen tab
            self.codegen_output.clear()
            self.codegen_output.append("LLVM IR code would be shown here in a complete implementation.")
            
        except Exception as e:
            self.output_console.append(f"JIT execution error: {e}")
    
    def run_with_python(self, source_code, ast):
        """Run the code using Python code generation."""
        try:
            # Generate temporary Python file
            with tempfile.NamedTemporaryFile(suffix='.py', delete=False) as temp:
                temp_file = temp.name
            
            # Generate Python code
            generated_file = generate_code(ast, temp_file)
            
            # Display generated code
            self.codegen_output.clear()
            with open(temp_file, 'r') as f:
                python_code = f.read()
                self.codegen_output.append(python_code)
            
            # Run the generated code
            result = subprocess.run(["python3", temp_file], 
                                    capture_output=True, text=True, check=True)
            
            # Display output
            self.output_console.append(result.stdout)
            
            # Clean up
            os.remove(temp_file)
            
        except Exception as e:
            self.output_console.append(f"Python execution error: {e}")
    
    def clear_output(self):
        """Clear the output console."""
        self.output_console.clear()
        self.exec_time_label.setText("Execution Time: 0.00s")
    
    def reset_code(self):
        """Reset the editor to the default code."""
        self.editor.setText(DEFAULT_CODE)

def main():
    """Main entry point for the application."""
    app = QApplication(sys.argv)
    
    # Set application style
    app.setStyle("Fusion")
    
    window = CLIDEApp()
    window.show()
    
    sys.exit(app.exec_())

if __name__ == "__main__":
    main() 