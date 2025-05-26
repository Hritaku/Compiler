#!/bin/bash
# Run the CLIDE web application with the improved version

echo "Starting CLIDE Web (Improved Version)..."
echo "Access the application at http://localhost:5050"

# Make sure Python environment is ready
if ! command -v python3 &> /dev/null; then
    echo "Error: Python 3 is not installed"
    exit 1
fi

# Install required packages if not already installed
pip install -r ../../requirements.txt

# Run the improved web application
python3 clide_web_modified.py 