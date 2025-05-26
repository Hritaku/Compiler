#!/bin/bash
# Run script for CLIDE CLI - Command-line version of the Custom Language IDE

# Ensure we have the required dependencies
echo "Checking dependencies..."
pip install -r ../../requirements.txt

# Run the CLI application
echo "Starting CLIDE CLI..."
python3 clide_cli.py "$@"

# Exit with the application's exit code
exit $? 