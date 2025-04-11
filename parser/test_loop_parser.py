from parser_loop import LoopParser
from ast_output import save_ast_to_file
import os

def test_range_loop():
    """Test parsing a range-based loop"""
    tokens = [
        ('LOOP', 'loop'),
        ('VAR', 'var'),
        ('IDENTIFIER', 'i'),
        ('ASSIGN', '='),
        ('NUMBER', '0'),
        ('COMMA', ','),
        ('NUMBER', '10'),
        ('COMMA', ','),
        ('NUMBER', '1'),
        ('BEGIN', 'BEGIN'),
        ('PRINT', 'print'),
        ('STRING', '"Iteration"'),
        ('NEWLINE', '\n'),
        ('END', 'END'),
        ('NEWLINE', '\n')
    ]
    
    parser = LoopParser(tokens)
    ast = parser.parse_loop()
    
    expected = {
        'type': 'range_loop',
        'variable': 'i',
        'start': 0,
        'end': 10,
        'step': 1,
        'body': [
            {
                'type': 'printContent',
                'value': [
                    {
                        'type': 'stringLiteral',
                        'value': '"Iteration"'
                    }
                ]
            }
        ]
    }
    
    print("\nTest Case: range_loop")
    print("Status:", "Passed" if ast == expected else "Failed")
    print("-" * 50)

def test_array_loop():
    """Test parsing an array/string loop"""
    tokens = [
        ('LOOP', 'loop'),
        ('VAR', 'var'),
        ('IDENTIFIER', 'ch'),
        ('ASSIGN', '='),
        ('IDENTIFIER', 'strVar'),
        ('COMMA', ','),
        ('NUMBER', '0'),
        ('COMMA', ','),
        ('NUMBER', '5'),
        ('COMMA', ','),
        ('NUMBER', '1'),
        ('BEGIN', 'BEGIN'),
        ('PRINT', 'print'),
        ('STRING', '"Character"'),
        ('NEWLINE', '\n'),
        ('END', 'END'),
        ('NEWLINE', '\n')
    ]
    
    parser = LoopParser(tokens)
    ast = parser.parse_loop()
    
    expected = {
        'type': 'array_loop',
        'variable': 'ch',
        'array': 'strVar',
        'start': 0,
        'end': 5,
        'step': 1,
        'body': [
            {
                'type': 'printContent',
                'value': [
                    {
                        'type': 'stringLiteral',
                        'value': '"Character"'
                    }
                ]
            }
        ]
    }
    
    print("\nTest Case: array_loop")
    print("Status:", "Passed" if ast == expected else "Failed")
    print("-" * 50)

def test_identifier_loop():
    """Test parsing an identifier-based loop"""
    tokens = [
        ('LOOP', 'loop'),
        ('VAR', 'var'),
        ('IDENTIFIER', 'i'),
        ('ASSIGN', '='),
        ('IDENTIFIER', 'someIndex'),
        ('COMMA', ','),
        ('NUMBER', '100'),
        ('COMMA', ','),
        ('NUMBER', '2'),
        ('BEGIN', 'BEGIN'),
        ('PRINT', 'print'),
        ('STRING', '"Index"'),
        ('NEWLINE', '\n'),
        ('END', 'END'),
        ('NEWLINE', '\n')
    ]
    
    parser = LoopParser(tokens)
    ast = parser.parse_loop()
    
    expected = {
        'type': 'identifier_loop',
        'variable': 'i',
        'index': 'someIndex',
        'end': 100,
        'step': 2,
        'body': [
            {
                'type': 'printContent',
                'value': [
                    {
                        'type': 'stringLiteral',
                        'value': '"Index"'
                    }
                ]
            }
        ]
    }
    
    print("\nTest Case: identifier_loop")
    print("Status:", "Passed" if ast == expected else "Failed")
    print("-" * 50)

if __name__ == "__main__":
    print("Running Loop Parser Tests...")
    test_range_loop()
    test_array_loop()
    test_identifier_loop() 