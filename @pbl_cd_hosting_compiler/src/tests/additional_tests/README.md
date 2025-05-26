# PBL Test Programs

This directory contains test programs for the PBL (Programming Beginners Language) compiler.

## Test Programs

### complex_test.pbl
A comprehensive test program that demonstrates multiple language features together, including:
- Recursive Fibonacci function
- Array operations
- Loop control statements
- Conditional execution

### factorial_test.pbl
A simple recursive factorial calculator that demonstrates:
- Recursive function implementation
- Parameter passing
- Loop iteration

### bubble_sort.pbl
An implementation of the bubble sort algorithm that demonstrates:
- Array manipulation
- Nested loops
- Conditional statements
- Function returns with arrays

### language_features.pbl
A comprehensive test of various language features:
- Arithmetic operations (+, -, *, /, %)
- Logical operations (AND, OR, NOT, XOR)
- Conditional statements (IF, ELSE IF, ELSE)
- Nested loops and loop control
- String concatenation
- Array operations

## Running Tests

To run these tests, use the run_additional_tests.py script from the parent directory:

```bash
# Run all tests
python3 run_additional_tests.py

# Run a specific test
python3 run_additional_tests.py additional_tests/factorial_test.pbl
```

The generated Python code will be placed in the test_outputs directory. 