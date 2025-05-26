# PBL Compiler Project

A comprehensive compiler implementation for the PBL (Programming Basics Language) with multiple interfaces including web, GUI, and CLI.

## Project Structure

The project is organized into the following directories:

- `src/`: Source code for all compiler components
  - `compiler/`: Core compiler components (lexer, parser, semantic analyzer, etc.)
  - `jit_compiler/`: JIT compilation support using LLVM
  - `web/`: Web interface using Flask
  - `gui/`: Desktop GUI using PyQt5
  - `cli/`: Command-line interface
  - `utils/`: Utility functions and shared code
  - `examples/`: Example PBL programs
  - `tests/`: Test suites for different components
- `docs/`: Documentation including language specification and project history

## Getting Started

### Prerequisites

- Python 3.6 or higher
- LLVM libraries for JIT compilation
- PyQt5 for GUI interface (optional)
- Flask for web interface (optional)

### Running the Compiler

The project includes a unified runner script that can launch any of the interfaces:

```bash
# Run the GUI interface (default)
python run.py --mode gui

# Run the CLI interface
python run.py --mode cli --file examples/factorial.pbl

# Run the web interface
python run.py --mode web
```

### Special Environment Support

For WSL (Windows Subsystem for Linux) users:

```bash
python run.py --mode gui --wsl
```

For Wayland users:

```bash
python run.py --mode gui --wayland
```

## Features

- Complete PBL language implementation
- Multiple interfaces (GUI, CLI, web)
- JIT compilation using LLVM
- Python code generation
- Comprehensive test suite
- Example programs

## Documentation

See the `docs/` directory for detailed documentation on:
- Language specification
- Project history
- Implementation details 