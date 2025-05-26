#!/usr/bin/env python3
"""
CLIDE CLI - Command-line version of the Custom Language IDE with JIT Support
This is a fallback version that works without GUI for environments like WSL.
"""

import sys
import os
import time
import tempfile
import subprocess
import argparse
from pathlib import Path

# Add parent directory to path for imports
sys.path.append(str(Path(__file__).parent))

# Import compiler components
from pbl_parser import parse
from pbl_code_generator import generate_code
from jit_compiler.pbl_jit import compile_and_execute_pbl

def read_file(filename):
    """Read the contents of a file."""
    with open(filename, 'r') as f:
        return f.read()

def run_with_jit(source_code, debug=False):
    """Run the code using JIT compilation."""
    try:
        print("=== Running with JIT ===\n")
        start_time = time.time()
        result = compile_and_execute_pbl(source_code, debug=debug)
        end_time = time.time()
        exec_time = end_time - start_time
        
        print(f"\nResult: {result}")
        print(f"Execution Time: {exec_time:.4f}s")
        
        return result, exec_time
    except Exception as e:
        print(f"JIT execution error: {e}")
        return None, 0

def run_with_python(source_code, debug=False):
    """Run the code using Python code generation."""
    try:
        print("=== Running with Python ===\n")
        start_time = time.time()
        
        # Parse the code
        ast, errors = parse(source_code)
        if errors:
            print("Parsing errors:")
            for error in errors:
                print(f"  {error}")
            return None, 0
        
        # Generate temporary Python file
        with tempfile.NamedTemporaryFile(suffix='.py', delete=False) as temp:
            temp_file = temp.name
        
        # Generate Python code
        generate_code(ast, temp_file)
        
        if debug:
            print("Generated Python code:")
            with open(temp_file, 'r') as f:
                print(f.read())
        
        # Run the generated code
        result = subprocess.run(["python3", temp_file], 
                                capture_output=True, text=True, check=True)
        
        # Display output
        print(result.stdout)
        
        end_time = time.time()
        exec_time = end_time - start_time
        print(f"Execution Time: {exec_time:.4f}s")
        
        # Clean up
        os.remove(temp_file)
        
        return result.stdout, exec_time
    except Exception as e:
        print(f"Python execution error: {e}")
        return None, 0

def run_example(filename, use_jit=True, debug=False):
    """Run an example file."""
    try:
        source_code = read_file(filename)
        print(f"Running file: {filename}")
        print("=" * 40)
        
        if use_jit:
            return run_with_jit(source_code, debug)
        else:
            return run_with_python(source_code, debug)
    except FileNotFoundError:
        print(f"File not found: {filename}")
        return None, 0

def main():
    """Main entry point for the CLI application."""
    parser = argparse.ArgumentParser(description="CLIDE CLI - Command-line version of the Custom Language IDE")
    parser.add_argument("file", nargs="?", help="PBL file to run")
    parser.add_argument("--no-jit", action="store_true", help="Disable JIT compilation")
    parser.add_argument("--debug", action="store_true", help="Enable debug output")
    parser.add_argument("--list-examples", action="store_true", help="List available examples")
    parser.add_argument("--example", help="Run a built-in example")
    
    args = parser.parse_args()
    
    # Check if we should list examples
    if args.list_examples:
        examples_dir = Path("examples")
        if examples_dir.exists() and examples_dir.is_dir():
            print("Available examples:")
            for example in examples_dir.glob("*.pbl"):
                print(f"  {example.name}")
        else:
            print("No examples directory found.")
        return
    
    # Check if we should run an example
    if args.example:
        example_path = Path("examples") / args.example
        if not example_path.exists() and not args.example.endswith(".pbl"):
            example_path = Path("examples") / f"{args.example}.pbl"
        
        if example_path.exists():
            run_example(str(example_path), not args.no_jit, args.debug)
        else:
            print(f"Example not found: {args.example}")
            print("Use --list-examples to see available examples.")
        return
    
    # Check if we should run a file
    if args.file:
        run_example(args.file, not args.no_jit, args.debug)
        return
    
    # If no file or example is specified, show interactive menu
    print("CLIDE CLI - Command-line version of the Custom Language IDE")
    print("=" * 50)
    
    examples_dir = Path("examples")
    if examples_dir.exists() and examples_dir.is_dir():
        examples = list(examples_dir.glob("*.pbl"))
        
        if examples:
            print("\nAvailable examples:")
            for i, example in enumerate(examples, 1):
                print(f"  {i}. {example.name}")
            
            try:
                choice = input("\nSelect an example to run (number) or 'q' to quit: ")
                if choice.lower() == 'q':
                    return
                
                choice_idx = int(choice) - 1
                if 0 <= choice_idx < len(examples):
                    use_jit = input("Use JIT? (y/n, default: y): ").lower() != 'n'
                    debug = input("Enable debug output? (y/n, default: n): ").lower() == 'y'
                    run_example(str(examples[choice_idx]), use_jit, debug)
                else:
                    print("Invalid selection.")
            except (ValueError, IndexError):
                print("Invalid input.")
        else:
            print("No examples found in the examples directory.")
    else:
        print("No examples directory found.")

if __name__ == "__main__":
    main() 