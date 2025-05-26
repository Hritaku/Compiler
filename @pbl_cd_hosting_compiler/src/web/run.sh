#!/bin/bash
# Run script for CLIDE Web application

# Make sure Python environment is ready
if ! command -v python3 &> /dev/null; then
    echo "Error: Python 3 is not installed"
    exit 1
fi

# Install required packages if not already installed
echo "Installing required packages..."
pip install flask flask_cors llvmlite

# Run the web application
echo "Starting CLIDE Web application..."
echo "Access the application at http://localhost:5050"
cd "$(dirname "$0")"
python3 app.py 