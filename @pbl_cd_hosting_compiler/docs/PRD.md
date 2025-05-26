📄 PRD: GUI for Custom Language with JIT Support

Project Title: Custom Language IDE (CLIDE)

Version: v1.0
Date: \[2025-05-25]

🧩 Overview:
This GUI-based tool allows developers to write, run, and debug programs written in your custom language with real-time output, JIT compilation, and helpful documentation. It mimics a simple IDE with integrated code editor, output console, and detailed diagnostics from the compiler pipeline.

🎯 Goals:

* Provide a clean and minimal GUI for writing and running code
* Show compiler stages' output (lexer, parser, etc.)
* Educate users on language features through documentation + examples
* Enable real-time input/output through JIT integration

🔧 Features and Requirements

1. 📝 Text Editor Panel

Description:

* Core code-editing area to write programs in your language

Requirements:

* Multi-line text area (syntax highlighting optional in v1)

* Auto-filled boilerplate code on load:

  ```
  Namaste! Write code with "BeginLang" using JIT compiler.
  ```

* line numbers and basic syntax colors

* Clear or Reset button to re-fill with boilerplate

2. 📘 Documentation Panel

Description:

* Dedicated side section showing:

  * All language keywords, syntax, and features
  * Sample programs with expected output
  * Usage of BeginLang with JIT

Requirements:

* Markdown/HTML styled scrollable area
* Toggleable section (expand/collapse)
* Links to small examples

3. 🖥️ Output + Input Console Panel

Description:

* Area just below or beside the editor that:

  * Accepts user input (if needed by the program)
  * Displays program output (from JIT compiled code)

Requirements:

* Text display box for stdout (print-style output)
* Optional input prompt box (if your language supports input())
* "Run" button at the top which:

  * Triggers parsing → codegen → JIT
  * Shows output or errors
* Clear Output button
* Display execution time and toggle:

  * Checkbox or switch to run with or without JIT
  * Show time taken for both modes to compare performance

4. 🧠 Compiler Pipeline Tabs

Description:

* Tabbed pane for showing internal states:

  * Lexer Output
  * Parser Tree (raw or visual)
  * Semantic Analyzer Output
  * Generated LLVM IR / Assembly

Requirements:

* Tab system with labels: Lexer | Parser | Semantic | Codegen
* Each tab has a scrollable textbox
* Errors or debug info from each phase are displayed separately
* Optional color for warnings / errors (red for error, yellow for warn)

5. 🚀 Run Flow (Backend Integration)

* On Run:

  1. Read source code from editor
  2. Tokenize (Lexer)
  3. Build AST (Parser)
  4. Check Types (Semantic)
  5. Generate LLVM IR
  6. JIT Compile IR (if enabled)
  7. Run and capture output
  8. Show errors/output in appropriate tabs
  9. Display execution time and mode (JIT or non-JIT)

📐 UI Layout

Suggested (Flexible):

| Top Bar | Run ▶ | Clear | Reset | \[ ] Use JIT | Execution Time: 0.00s |
| ------- | ----- | ----- | ----- | ------------ | --------------------- |

| Left Column        | Right Column              |
| ------------------ | ------------------------- |
| Text Editor (60%)  | Output Console (40%)      |
| Docs (Collapsible) | Tabs (Lexer, Parser, ...) |

🎨 Tech Stack Suggestions 

* Language: Python
* GUI Framework: PyQt5, Tkinter, or Electron (if web-based)
* Backend:

  * Custom language compiler (your existing code)
  * JIT using llvmlite
* Styling: CSS-like for PyQt or HTML for Electron

📦 Deliverables

* Single standalone GUI app (or web-based app)
* Able to edit → run → get output
* See per-phase errors
* Docs section with examples
* Export or save code (optional)

📌 Notes

* Keep v1 light and focused
* Syntax highlighting and AST visualization are stretch goals
* All backend logs should be routed to GUI tabs — no terminal spam
* JIT execution must be sandboxed (handle runtime errors cleanly)
