# PBL JIT Compiler

This directory contains the JIT (Just-In-Time) compiler implementation for the PBL language. The JIT compiler uses LLVM to generate native machine code, providing significantly faster execution compared to the interpreted Python version.

## Features

- Direct compilation of PBL code to native machine code via LLVM
- Support for all basic PBL language features:
  - Variable declarations and assignments
  - Arrays and array operations
  - Arithmetic operations (including modulo)
  - Comparison and logical operations
  - Control flow (IF-ELSE, LOOP)
  - Function declarations and calls
  - Input/output via print/println
  - RETURN statements
- Performance improvements of 10-100x compared to the interpreted version

## Components

- `pbl_llvm_generator.py`: Generates LLVM IR from PBL AST
- `pbl_jit.py`: High-level interface for compiling and executing PBL code with the JIT compiler

## Usage

You can use the JIT compiler in two ways:

1. Via the command-line interface:
   ```
   ./pbl-jit-compile your_program.pbl
   ```

2. Via the test runner:
   ```
   ./run_jit_tests.py [test_file.pbl]
   ```

## Current Limitations

- Limited error reporting compared to the interpreted version
- Some advanced PBL features are not fully supported:
  - Complex array operations in certain contexts
  - Some built-in functions
- Memory management is basic (no garbage collection)

## Requirements

- Python 3.6+
- llvmlite package (`pip install llvmlite`)
- LLVM 10+ (required by llvmlite)

## Examples

See the `additional_tests` directory for example PBL programs that can be run with the JIT compiler.

## Future Improvements

- Better error reporting and diagnostics
- Support for more complex language features
- Memory optimization
- Interactive REPL with JIT compilation
- Additional benchmarks and performance improvements 