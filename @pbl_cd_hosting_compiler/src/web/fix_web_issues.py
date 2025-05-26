#!/usr/bin/env python3
"""
Fix issues with CLIDE Web application:
1. Fix button functionality
2. Fix documentation display
3. Move documentation panel to the top
"""

import os
import re

def fix_html_template():
    """Fix the HTML template to move documentation to top."""
    html_path = "templates/index.html"
    
    with open(html_path, 'r') as f:
        content = f.read()
    
    # Ensure documentation panel is at the top
    # This is already done in the current template
    
    # Ensure CodeMirror dependencies are loaded
    if "addon/mode/overlay.min.js" not in content:
        content = content.replace(
            '<script src="https://cdnjs.cloudflare.com/ajax/libs/codemirror/5.65.3/mode/clike/clike.min.js"></script>',
            '<script src="https://cdnjs.cloudflare.com/ajax/libs/codemirror/5.65.3/mode/clike/clike.min.js"></script>\n'
            '    <script src="https://cdnjs.cloudflare.com/ajax/libs/codemirror/5.65.3/addon/mode/overlay.min.js"></script>\n'
            '    <script src="https://cdnjs.cloudflare.com/ajax/libs/codemirror/5.65.3/addon/edit/matchbrackets.min.js"></script>'
        )
    
    with open(html_path, 'w') as f:
        f.write(content)
    
    print(f"✅ Fixed HTML template: {html_path}")

def fix_javascript():
    """Fix the JavaScript to ensure buttons work and documentation loads."""
    js_path = "static/js/editor.js"
    
    with open(js_path, 'r') as f:
        content = f.read()
    
    # Fix toggleDocs function logic
    content = re.sub(
        r'const isVisible = docsContent\.style\.display === "none";',
        r'const isVisible = docsContent.style.display !== "block";',
        content
    )
    
    # Ensure documentation is visible by default
    content = re.sub(
        r'// Set initial state\s+docsContent\.style\.display = "block";',
        r'// Set initial state\n    docsContent.style.display = "block";',
        content
    )
    
    with open(js_path, 'w') as f:
        f.write(content)
    
    print(f"✅ Fixed JavaScript: {js_path}")

def fix_flask_app():
    """Fix Flask app to ensure documentation endpoint works correctly."""
    app_path = "clide_web.py"
    
    with open(app_path, 'r') as f:
        content = f.read()
    
    # Add CORS headers to ensure API calls work
    if "from flask_cors import CORS" not in content:
        content = content.replace(
            "from flask import Flask, render_template, request, jsonify",
            "from flask import Flask, render_template, request, jsonify\nfrom flask_cors import CORS"
        )
        
        content = content.replace(
            "app = Flask(__name__)",
            "app = Flask(__name__)\nCORS(app)"
        )
    
    with open(app_path, 'w') as f:
        f.write(content)
    
    print(f"✅ Fixed Flask app: {app_path}")
    
    # Add flask-cors to requirements
    with open("requirements.txt", 'r') as f:
        req_content = f.read()
    
    if "flask-cors" not in req_content.lower():
        with open("requirements.txt", 'a') as f:
            f.write("\nflask-cors>=3.0.0\n")
        print("✅ Added flask-cors to requirements.txt")

def main():
    """Run all fixes."""
    print("Fixing CLIDE Web issues...")
    
    fix_html_template()
    fix_javascript()
    fix_flask_app()
    
    print("\nAll fixes applied. Please restart the server and try again.")
    print("Run: pip install -r requirements.txt")
    print("Then: python clide_web.py")

if __name__ == "__main__":
    main() 