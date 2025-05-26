#!/usr/bin/env python3
"""
Simple benchmark script to compare JIT and Python performance.
"""

import os
import sys
import time
import tempfile
import subprocess
from pathlib import Path

# Add parent directory to path for imports
sys.path.append(str(Path(__file__).parent))

# Import necessary modules
from pbl_parser import parse
from pbl_code_generator import generate_code
from jit_compiler.pbl_jit import compile_and_execute_pbl

# Test file
TEST_FILE = "additional_tests/simple_recursive.pbl"

# Number of iterations for the benchmark
ITERATIONS = 5

def run_python_version():
    """Run the Python code generator version and measure time."""
    # Parse the PBL code
    with open(TEST_FILE, "r") as f:
        source_code = f.read()
    
    ast, errors = parse(source_code)
    if errors:
        print("Parse errors:")
        for error in errors:
            print(f"  {error}")
        return None
    
    # Generate Python code
    with tempfile.NamedTemporaryFile(suffix='.py', delete=False) as temp:
        temp_file = temp.name
    
    generate_code(ast, temp_file)
    
    # Run the Python code and measure time
    times = []
    for i in range(ITERATIONS):
        start_time = time.time()
        subprocess.run(["python3", temp_file], check=True, 
                      stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        end_time = time.time()
        times.append(end_time - start_time)
        print(f"Python run {i+1}: {times[-1]:.4f}s")
    
    # Clean up
    os.remove(temp_file)
    
    # Calculate average time
    avg_time = sum(times) / len(times)
    print(f"Average Python time: {avg_time:.4f}s")
    
    return avg_time

def run_jit_version():
    """Run the JIT compiler version and measure time."""
    # Read the PBL code
    with open(TEST_FILE, "r") as f:
        source_code = f.read()
    
    # Run the JIT compiler and measure time
    times = []
    for i in range(ITERATIONS):
        start_time = time.time()
        compile_and_execute_pbl(source_code, debug=False)
        end_time = time.time()
        times.append(end_time - start_time)
        print(f"JIT run {i+1}: {times[-1]:.4f}s")
    
    # Calculate average time
    avg_time = sum(times) / len(times)
    print(f"Average JIT time: {avg_time:.4f}s")
    
    return avg_time

def main():
    """Run the benchmark and compare results."""
    print("=" * 60)
    print("PBL Recursive Factorial Benchmark")
    print("=" * 60)
    
    print("\nRunning Python version:")
    python_time = run_python_version()
    
    print("\nRunning JIT version:")
    jit_time = run_jit_version()
    
    if python_time and jit_time:
        speedup = python_time / jit_time
        print("\n" + "=" * 60)
        print("BENCHMARK RESULTS")
        print("=" * 60)
        print(f"Python time:  {python_time:.4f}s")
        print(f"JIT time:     {jit_time:.4f}s")
        print(f"Speedup:      {speedup:.2f}x")
        
        if speedup > 1:
            print(f"\nJIT is {speedup:.2f}x faster than Python")
        else:
            print(f"\nPython is {1/speedup:.2f}x faster than JIT")

if __name__ == "__main__":
    main() 