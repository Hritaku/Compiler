import json
import os

def save_ast(ast, test_name):
    """
    Save the AST to a JSON file with proper formatting
    """
    # Create the ast_outputs directory if it doesn't exist
    output_dir = 'ast_outputs'
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
    
    # Create a filename based on the test name
    filename = os.path.join(output_dir, f'{test_name}.json')
    
    # Convert tuples to lists for JSON serialization
    def convert_tuples(obj):
        if isinstance(obj, tuple):
            return list(obj)
        elif isinstance(obj, list):
            return [convert_tuples(item) for item in obj]
        elif isinstance(obj, dict):
            return {key: convert_tuples(value) for key, value in obj.items()}
        return obj
    
    # Convert the AST for JSON serialization
    json_ast = convert_tuples(ast)
    
    # Save with nice formatting
    with open(filename, 'w') as f:
        json.dump(json_ast, f, indent=2)
    
    return filename

def save_ast_to_file(ast, filename):
    """Save AST to a JSON file"""
    with open(filename, 'w') as f:
        json.dump(ast, f, indent=2) 