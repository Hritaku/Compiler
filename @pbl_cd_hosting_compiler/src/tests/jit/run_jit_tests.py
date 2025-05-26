#!/usr/bin/env python3
"""
Run PBL tests using the JIT compiler.
This script executes all PBL test files in the additional_tests directory using the JIT compiler.
"""

import os
import sys
import glob
import time
import subprocess
from pathlib import Path
import argparse

# Add project directory to Python path
script_dir = Path(__file__).resolve().parent
sys.path.append(str(script_dir))

# Import JIT compiler
try:
    from jit_compiler.pbl_jit import compile_and_execute_pbl
except ImportError as e:
    print(f"Error: Could not import JIT compiler: {e}")
    print("Make sure llvmlite is installed.")
    print("Run: pip install llvmlite")
    sys.exit(1)

def run_test(pbl_file, debug=False):
    """Run a PBL test file using the JIT compiler."""
    test_name = os.path.basename(pbl_file).replace('.pbl', '')
    print(f"\n=== Running JIT Test: {test_name} ===")
    
    # Read the test file
    with open(pbl_file, "r") as f:
        source_code = f.read()
    
    print(f"Source file: {pbl_file}")
    
    # Compile and execute with JIT
    start_time = time.time()
    success = compile_and_execute_pbl(source_code, debug=debug)
    end_time = time.time()
    
    print(f"JIT compilation and execution time: {end_time - start_time:.4f} seconds")
    
    if success:
        print("Test completed successfully!")
        return True
    else:
        print("Test failed!")
        return False

def run_all_tests(debug=False):
    """Run all PBL test files in the additional_tests directory."""
    test_files = glob.glob("additional_tests/*.pbl")
    
    if not test_files:
        print("No test files found in 'additional_tests' directory!")
        return
    
    print(f"Found {len(test_files)} test files.")
    
    # Run each test
    total_tests = len(test_files)
    passed_tests = 0
    
    for test_file in test_files:
        if run_test(test_file, debug=debug):
            passed_tests += 1
    
    # Print summary
    print("\n=== Test Summary ===")
    print(f"Total tests: {total_tests}")
    print(f"Passed tests: {passed_tests}")
    print(f"Failed tests: {total_tests - passed_tests}")
    
    if passed_tests == total_tests:
        print("\nAll tests passed!")
    else:
        print(f"\n{total_tests - passed_tests} tests failed!")
    
    return passed_tests == total_tests

def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(description="Run PBL tests using the JIT compiler")
    parser.add_argument("--debug", action="store_true", help="Print debug information")
    parser.add_argument("file", nargs="?", help="Specific PBL file to test (optional)")
    
    args = parser.parse_args()
    
    if args.file:
        if not os.path.exists(args.file):
            print(f"Error: File {args.file} does not exist")
            return 1
        
        if run_test(args.file, debug=args.debug):
            return 0
        else:
            return 1
    else:
        if run_all_tests(debug=args.debug):
            return 0
        else:
            return 1

if __name__ == "__main__":
    sys.exit(main()) 