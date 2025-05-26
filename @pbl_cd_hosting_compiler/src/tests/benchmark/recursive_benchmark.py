#!/usr/bin/env python3
"""
Specialized benchmark for recursive factorial calculation.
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
TEST_FILE = "additional_tests/recursive_benchmark.pbl"

# Number of iterations for the benchmark
ITERATIONS = 10

def benchmark_python_generation():
    """Benchmark the Python code generation and execution time."""
    # Check if the file can be parsed and code-generated correctly
    with open(TEST_FILE, "r") as f:
        source_code = f.read()
    
    ast, errors = parse(source_code)
    if errors:
        print("Parse errors:")
        for error in errors:
            print(f"  {error}")
        return None
    
    # Generate code to a temporary file
    with tempfile.NamedTemporaryFile(suffix='.py', delete=False) as temp:
        temp_file = temp.name
    
    try:
        generate_code(ast, temp_file)
        # Test if the generated code runs
        subprocess.run(["python3", temp_file], check=True, 
                      stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    except Exception as e:
        print(f"Error with Python code generation: {e}")
        if os.path.exists(temp_file):
            os.remove(temp_file)
        return None
    
    # Now run the actual benchmark
    execution_times = []
    
    for i in range(ITERATIONS):
        print(f"Python run {i+1}/{ITERATIONS}")
        
        # Measure execution time only
        exec_start = time.time()
        subprocess.run(["python3", temp_file], check=True, 
                      stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        exec_end = time.time()
        
        execution_times.append(exec_end - exec_start)
        print(f"  Time: {execution_times[-1]:.4f}s")
    
    # Calculate average and median
    avg_time = sum(execution_times) / len(execution_times)
    median_time = sorted(execution_times)[len(execution_times) // 2]
    
    print(f"\nPython results:")
    print(f"  Minimum time: {min(execution_times):.4f}s")
    print(f"  Maximum time: {max(execution_times):.4f}s")
    print(f"  Average time: {avg_time:.4f}s")
    print(f"  Median time: {median_time:.4f}s")
    
    # Clean up
    try:
        os.remove(temp_file)
    except:
        pass
    
    return avg_time

def benchmark_jit_compilation():
    """Benchmark the JIT compilation and execution time."""
    # Check if the file can be JIT compiled correctly
    with open(TEST_FILE, "r") as f:
        source_code = f.read()
    
    try:
        compile_and_execute_pbl(source_code, debug=False)
    except Exception as e:
        print(f"JIT compilation failed: {e}")
        return None
    
    # Now run the actual benchmark
    execution_times = []
    
    for i in range(ITERATIONS):
        print(f"JIT run {i+1}/{ITERATIONS}")
        
        # Measure JIT compilation and execution time
        jit_start = time.time()
        compile_and_execute_pbl(source_code, debug=False)
        jit_end = time.time()
        
        execution_times.append(jit_end - jit_start)
        print(f"  Time: {execution_times[-1]:.4f}s")
    
    # Calculate average and median
    avg_time = sum(execution_times) / len(execution_times)
    median_time = sorted(execution_times)[len(execution_times) // 2]
    
    print(f"\nJIT results:")
    print(f"  Minimum time: {min(execution_times):.4f}s")
    print(f"  Maximum time: {max(execution_times):.4f}s")
    print(f"  Average time: {avg_time:.4f}s")
    print(f"  Median time: {median_time:.4f}s")
    
    return avg_time

def run_benchmark():
    """Run the benchmark and display results."""
    print("=" * 80)
    print("Recursive Factorial Benchmark")
    print("=" * 80)
    
    print("\nRunning Python code generation benchmark:")
    python_time = benchmark_python_generation()
    
    print("\nRunning JIT compilation benchmark:")
    jit_time = benchmark_jit_compilation()
    
    if python_time and jit_time:
        speedup = python_time / jit_time
        
        print("\n" + "=" * 80)
        print("BENCHMARK SUMMARY")
        print("=" * 80)
        print(f"Python average time: {python_time:.4f}s")
        print(f"JIT average time:    {jit_time:.4f}s")
        print(f"Speedup:             {speedup:.2f}x")
        
        # More detailed comparison
        if speedup > 1:
            print(f"\nJIT is {speedup:.2f}x faster than Python!")
        else:
            print(f"\nPython is {1/speedup:.2f}x faster than JIT!")

if __name__ == "__main__":
    run_benchmark() 