#!/usr/bin/env python3
"""
Benchmark comparing PBL JIT compilation vs Python code generation.
"""

import os
import sys
import time
import subprocess
from pathlib import Path

# Add parent directory to path for imports
sys.path.append(str(Path(__file__).parent.parent))

from pbl_parser import parse
import pbl_code_generator
from jit_compiler.pbl_jit import compile_and_execute_pbl

TEST_PROGRAMS = [
    "additional_tests/factorial_test.pbl",
    "additional_tests/bubble_sort.pbl",
    "additional_tests/complex_test.pbl",
    "additional_tests/jit_test.pbl"
]

def benchmark_python_generation(source_code, filename):
    """Benchmark the Python code generation and execution."""
    print(f"\nBenchmarking Python generation for {filename}:")
    
    start_time = time.time()
    
    # Parse
    ast, parse_errors = parse(source_code)
    if parse_errors:
        print("  Parse errors:", parse_errors)
        return None
    
    parse_time = time.time()
    print(f"  Parse time: {parse_time - start_time:.4f}s")
    
    # Generate Python code
    output_file = f"benchmark_output_{Path(filename).stem}.py"
    try:
        generated_file = pbl_code_generator.generate_code(ast, output_file)
    except Exception as e:
        print(f"  Code generation error: {e}")
        return None
    
    gen_time = time.time()
    print(f"  Code generation time: {gen_time - parse_time:.4f}s")
    
    # Execute the generated code
    try:
        exec_start = time.time()
        subprocess.run(["python3", output_file], check=True, capture_output=True)
        exec_time = time.time()
        print(f"  Execution time: {exec_time - exec_start:.4f}s")
        print(f"  Total time: {exec_time - start_time:.4f}s")
        
        # Clean up
        os.remove(output_file)
        
        return {
            "parse_time": parse_time - start_time,
            "gen_time": gen_time - parse_time,
            "exec_time": exec_time - exec_start,
            "total_time": exec_time - start_time
        }
    except subprocess.CalledProcessError as e:
        print(f"  Execution error: {e}")
        if os.path.exists(output_file):
            os.remove(output_file)
        return None

def benchmark_jit_compilation(source_code, filename):
    """Benchmark the JIT compilation and execution."""
    print(f"\nBenchmarking JIT compilation for {filename}:")
    
    # Capture stdout to avoid output interference
    old_stdout = sys.stdout
    sys.stdout = open(os.devnull, 'w')
    
    start_time = time.time()
    
    try:
        # Use the JIT compiler's function
        result = compile_and_execute_pbl(source_code, debug=False)
        
        # Restore stdout
        sys.stdout.close()
        sys.stdout = old_stdout
        
        end_time = time.time()
        
        if not result:
            print("  JIT compilation failed")
            return None
        
        total_time = end_time - start_time
        print(f"  Total JIT time: {total_time:.4f}s")
        return {"total_time": total_time}
    
    except Exception as e:
        # Restore stdout
        sys.stdout.close()
        sys.stdout = old_stdout
        
        print(f"  JIT error: {e}")
        return None

def run_benchmarks():
    """Run benchmarks for all test programs."""
    results = {}
    
    for test_file in TEST_PROGRAMS:
        if not os.path.exists(test_file):
            print(f"Test file {test_file} not found, skipping")
            continue
        
        print(f"\n{'='*50}")
        print(f"Benchmarking {test_file}")
        print(f"{'='*50}")
        
        with open(test_file, 'r') as f:
            source_code = f.read()
        
        # Benchmark Python generation
        py_results = benchmark_python_generation(source_code, test_file)
        
        # Benchmark JIT compilation
        jit_results = benchmark_jit_compilation(source_code, test_file)
        
        results[test_file] = {
            "python": py_results,
            "jit": jit_results
        }
    
    # Print summary
    print("\n\n")
    print("="*80)
    print("BENCHMARK SUMMARY")
    print("="*80)
    
    for test_file, data in results.items():
        print(f"\n{os.path.basename(test_file)}:")
        
        py_data = data["python"]
        jit_data = data["jit"]
        
        if py_data and jit_data:
            speedup = py_data["total_time"] / jit_data["total_time"]
            print(f"  Python total time: {py_data['total_time']:.4f}s")
            print(f"  JIT total time:    {jit_data['total_time']:.4f}s")
            print(f"  Speedup:           {speedup:.2f}x")
        else:
            if not py_data:
                print("  Python generation failed")
            if not jit_data:
                print("  JIT compilation failed")

if __name__ == "__main__":
    run_benchmarks() 