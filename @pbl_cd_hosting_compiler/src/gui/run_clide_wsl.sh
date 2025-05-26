#!/bin/bash
# Run script for CLIDE in WSL - Custom Language IDE with JIT Support

# Ensure we have the required dependencies
echo "Checking dependencies..."
pip install -r requirements.txt

# Run the GUI application with offscreen platform
echo "Starting CLIDE with offscreen platform..."
export QT_QPA_PLATFORM=offscreen
python3 clide.py

# Exit with the application's exit code
exit $? 