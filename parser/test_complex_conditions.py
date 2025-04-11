import sys
import os

# Add the parent directory to the Python path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from parser_mai import parser
from ast_output import save_ast

def test_parser(tokens, expected_output, test_name):
    try:
        result = parser(tokens)
        print("\nTest Case:", test_name)
        print("Input Tokens:", tokens)
        print("Output AST:", result)
        print("Expected Output:", expected_output)
        
        # Save the AST to a file
        output_file = save_ast(result, test_name)
        print(f"AST saved to: {output_file}")
        
        print("Test Passed!" if str(result) == str(expected_output) else "Test Failed!")
        print("-" * 50)
    except Exception as e:
        print(f"Error in test case {test_name}: {e}")
        print("-" * 50)

# Test Case 1: Simple AND condition
test_case_1 = [
    ('IF', 'if'),
    ('IDENTIFIER', 'x'),
    ('GREATER', '>'),
    ('NUMBER', '10'),
    ('AND', 'and'),
    ('IDENTIFIER', 'y'),
    ('LESS', '<'),
    ('NUMBER', '5'),
    ('BEGIN', 'BEGIN'),
    ('PRINT', 'print'),
    ('STRING', '"Both conditions met"'),
    ('NEWLINE', '\n'),
    ('END', 'END'),
    ('NEWLINE', '\n')
]

expected_1 = [{
    'type': 'if_statement',
    'condition': {
        'type': 'complex_condition',
        'operator': 'AND',
        'left': {
            'type': 'condition',
            'left': ('IDENTIFIER', 'x'),
            'operator': ('GREATER', '>'),
            'right': ('NUMBER', '10')
        },
        'right': {
            'type': 'condition',
            'left': ('IDENTIFIER', 'y'),
            'operator': ('LESS', '<'),
            'right': ('NUMBER', '5')
        }
    },
    'if_block': [
        ('PRINT', 'print'),
        ('STRING', '"Both conditions met"'),
        ('NEWLINE', '\n')
    ],
    'else_block': None
}]

# Test Case 2: Simple OR condition
test_case_2 = [
    ('IF', 'if'),
    ('IDENTIFIER', 'a'),
    ('EQUAL_EQUAL', '=='),
    ('NUMBER', '0'),
    ('OR', 'or'),
    ('IDENTIFIER', 'b'),
    ('EQUAL_EQUAL', '=='),
    ('NUMBER', '0'),
    ('BEGIN', 'BEGIN'),
    ('PRINT', 'print'),
    ('STRING', '"Either a or b is zero"'),
    ('NEWLINE', '\n'),
    ('END', 'END'),
    ('NEWLINE', '\n')
]

expected_2 = [{
    'type': 'if_statement',
    'condition': {
        'type': 'complex_condition',
        'operator': 'OR',
        'left': {
            'type': 'condition',
            'left': ('IDENTIFIER', 'a'),
            'operator': ('EQUAL_EQUAL', '=='),
            'right': ('NUMBER', '0')
        },
        'right': {
            'type': 'condition',
            'left': ('IDENTIFIER', 'b'),
            'operator': ('EQUAL_EQUAL', '=='),
            'right': ('NUMBER', '0')
        }
    },
    'if_block': [
        ('PRINT', 'print'),
        ('STRING', '"Either a or b is zero"'),
        ('NEWLINE', '\n')
    ],
    'else_block': None
}]

# Test Case 3: Multiple AND conditions
test_case_3 = [
    ('IF', 'if'),
    ('IDENTIFIER', 'x'),
    ('GREATER', '>'),
    ('NUMBER', '0'),
    ('AND', 'and'),
    ('IDENTIFIER', 'y'),
    ('GREATER', '>'),
    ('NUMBER', '0'),
    ('AND', 'and'),
    ('IDENTIFIER', 'z'),
    ('GREATER', '>'),
    ('NUMBER', '0'),
    ('BEGIN', 'BEGIN'),
    ('PRINT', 'print'),
    ('STRING', '"All numbers are positive"'),
    ('NEWLINE', '\n'),
    ('END', 'END'),
    ('NEWLINE', '\n')
]

expected_3 = [{
    'type': 'if_statement',
    'condition': {
        'type': 'complex_condition',
        'operator': 'AND',
        'left': {
            'type': 'complex_condition',
            'operator': 'AND',
            'left': {
                'type': 'condition',
                'left': ('IDENTIFIER', 'x'),
                'operator': ('GREATER', '>'),
                'right': ('NUMBER', '0')
            },
            'right': {
                'type': 'condition',
                'left': ('IDENTIFIER', 'y'),
                'operator': ('GREATER', '>'),
                'right': ('NUMBER', '0')
            }
        },
        'right': {
            'type': 'condition',
            'left': ('IDENTIFIER', 'z'),
            'operator': ('GREATER', '>'),
            'right': ('NUMBER', '0')
        }
    },
    'if_block': [
        ('PRINT', 'print'),
        ('STRING', '"All numbers are positive"'),
        ('NEWLINE', '\n')
    ],
    'else_block': None
}]

print("Running Complex Condition Parser Tests...")
test_parser(test_case_1, expected_1, "simple_and")
test_parser(test_case_2, expected_2, "simple_or")
test_parser(test_case_3, expected_3, "multiple_and") 