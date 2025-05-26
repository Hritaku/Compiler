#!/usr/bin/env python3
"""
PBL Compiler Runner Script
This script provides a unified way to run different interfaces for the PBL compiler.
"""

import os
import sys
import subprocess
import argparse

def main():
    parser = argparse.ArgumentParser(description='PBL Compiler Runner')
    parser.add_argument('--mode', choices=['gui', 'cli', 'web'], default='gui',
                        help='Interface mode (default: gui)')
    parser.add_argument('--wsl', action='store_true',
                        help='Use WSL-specific settings for GUI')
    parser.add_argument('--wayland', action='store_true',
                        help='Use Wayland-specific settings for GUI')
    parser.add_argument('--file', type=str,
                        help='PBL file to open (for CLI mode)')
    
    args = parser.parse_args()
    
    base_dir = os.path.dirname(os.path.abspath(__file__))
    
    if args.mode == 'gui':
        script_path = os.path.join(base_dir, 'src', 'gui')
        if args.wsl:
            script = os.path.join(script_path, 'run_clide_wsl.sh')
        elif args.wayland:
            script = os.path.join(script_path, 'run_clide_wayland.sh')
        else:
            if sys.platform == 'win32':
                script = os.path.join(script_path, 'run_clide.bat')
            else:
                script = os.path.join(script_path, 'run_clide.sh')
    
    elif args.mode == 'cli':
        script_path = os.path.join(base_dir, 'src', 'cli')
        script = os.path.join(script_path, 'run_cli.sh')
        if args.file:
            script += f' {args.file}'
    
    elif args.mode == 'web':
        script_path = os.path.join(base_dir, 'web')
        script = os.path.join(script_path, 'run.sh')
    
    # Make sure the script is executable
    if not script.endswith('.bat'):
        subprocess.run(['chmod', '+x', script])
    
    # Change to the script directory and run
    os.chdir(os.path.dirname(script))
    if sys.platform == 'win32' and script.endswith('.bat'):
        subprocess.run([script])
    else:
        subprocess.run(['bash', os.path.basename(script)])

if __name__ == "__main__":
    main() 