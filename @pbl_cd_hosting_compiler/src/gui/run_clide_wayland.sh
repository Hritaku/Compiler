#!/bin/bash
# Run script for CLIDE with Wayland - Custom Language IDE with JIT Support

# Ensure we have the required dependencies
echo "Checking dependencies..."
pip install -r requirements.txt

# Run the GUI application with Wayland platform
echo "Starting CLIDE with Wayland platform..."
export QT_QPA_PLATFORM=wayland
python3 clide.py

# Exit with the application's exit code
exit $? 