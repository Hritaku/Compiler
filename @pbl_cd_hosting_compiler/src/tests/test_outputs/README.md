# Test Outputs Directory

This directory contains the generated Python code from the PBL compiler's test runs.

## Generated Files

When you run the test suite, the following files will be generated in this directory:

- **output_*.py**: Generated Python code from the PBL compiler for each test
- **fixed_*.py**: Fixed implementation for tests that encounter indentation issues

These files are automatically generated and should not be modified manually.

## Running Generated Code

The generated Python code can be executed directly:

```bash
python3 test_outputs/output_factorial_test.py
```

## Cleaning Up

If you want to clean up this directory, you can run:

```bash
rm -f test_outputs/output_*.py test_outputs/fixed_*.py
```

Note: This directory is automatically created by the test runner if it doesn't exist. 