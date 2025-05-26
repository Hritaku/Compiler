#!/usr/bin/env python3
"""
Custom benchmark script to compare JIT and non-JIT performance.
"""

import os
import sys
import time
import subprocess
from pathlib import Path

# Add parent directory to path for imports
sys.path.append(str(Path(__file__).parent))

# Import necessary modules
from pbl_parser import parse
from pbl_code_generator import generate_code
from jit_compiler.pbl_jit import compile_and_execute_pbl

# List of test files to benchmark
TEST_FILES = [
    "additional_tests/array_test.pbl",
    "additional_tests/jit_benchmark_simple.pbl",
    "additional_tests/simple_array.pbl",
    "additional_tests/array_loop.pbl",
    "additional_tests/simple_test.pbl",
]

# Number of iterations for each benchmark to get more accurate results
ITERATIONS = 5

def benchmark_python_generation(file_path):
    """Benchmark the Python code generation and execution time."""
    total_parse_time = 0
    total_gen_time = 0
    total_exec_time = 0
    
    for _ in range(ITERATIONS):
        # Read the source code
        with open(file_path, "r") as f:
            source_code = f.read()
        
        # Measure parsing time
        parse_start = time.time()
        ast, errors = parse(source_code)
        parse_end = time.time()
        
        if errors:
            print("  Parse errors:")
            for error in errors:
                print(f"    {error}")
            return None
        
        # Measure code generation time
        gen_start = time.time()
        output_file = "benchmark_output.py"
        generate_code(ast, output_file)
        gen_end = time.time()
        
        # Measure execution time
        exec_start = time.time()
        try:
            subprocess.run(["python3", output_file], check=True, 
                          stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        except subprocess.CalledProcessError as e:
            print(f"  Execution error: {e}")
            return None
        exec_end = time.time()
        
        total_parse_time += (parse_end - parse_start)
        total_gen_time += (gen_end - gen_start)
        total_exec_time += (exec_end - exec_start)
    
    # Calculate averages
    avg_parse_time = total_parse_time / ITERATIONS
    avg_gen_time = total_gen_time / ITERATIONS
    avg_exec_time = total_exec_time / ITERATIONS
    avg_total_time = avg_parse_time + avg_gen_time + avg_exec_time
    
    print(f"  Average Parse time: {avg_parse_time:.4f}s")
    print(f"  Average Code generation time: {avg_gen_time:.4f}s")
    print(f"  Average Execution time: {avg_exec_time:.4f}s")
    print(f"  Average Total time: {avg_total_time:.4f}s")
    
    # Clean up
    try:
        os.remove(output_file)
    except:
        pass
    
    return avg_total_time

def benchmark_jit_compilation(file_path):
    """Benchmark the JIT compilation and execution time."""
    total_jit_time = 0
    
    for _ in range(ITERATIONS):
        # Read the source code
        with open(file_path, "r") as f:
            source_code = f.read()
        
        # Measure JIT compilation and execution time
        jit_start = time.time()
        try:
            compile_and_execute_pbl(source_code, debug=False)
        except Exception as e:
            print(f"  JIT compilation failed: {e}")
            return None
        jit_end = time.time()
        
        total_jit_time += (jit_end - jit_start)
    
    # Calculate average
    avg_jit_time = total_jit_time / ITERATIONS
    print(f"  Average JIT time: {avg_jit_time:.4f}s")
    
    return avg_jit_time

def run_benchmarks():
    """Run benchmarks for all test files."""
    results = {}
    
    for file_path in TEST_FILES:
        print("\n" + "=" * 60)
        print(f"Benchmarking {file_path}")
        print("=" * 60)
        
        print("\nPython code generation and execution:")
        python_time = benchmark_python_generation(file_path)
        
        print("\nJIT compilation and execution:")
        jit_time = benchmark_jit_compilation(file_path)
        
        if python_time and jit_time:
            speedup = python_time / jit_time
            results[file_path] = {
                "python_time": python_time,
                "jit_time": jit_time,
                "speedup": speedup
            }
    
    # Print summary
    print("\n\n" + "=" * 80)
    print("BENCHMARK SUMMARY")
    print("=" * 80)
    
    for file_path, result in results.items():
        test_name = os.path.basename(file_path)
        print(f"\n{test_name}:")
        print(f"  Python total time: {result['python_time']:.4f}s")
        print(f"  JIT total time:    {result['jit_time']:.4f}s")
        print(f"  Speedup:           {result['speedup']:.2f}x")

if __name__ == "__main__":
    run_benchmarks() 