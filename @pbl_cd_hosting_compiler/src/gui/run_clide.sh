#!/bin/bash
# Run script for CLIDE - Custom Language IDE with JIT Support

# Ensure we have the required dependencies
echo "Checking dependencies..."
pip install -r ../../requirements.txt

# Run the GUI application
echo "Starting CLIDE..."
python3 clide.py

# Exit with the application's exit code
exit $? 