import ast  # safer than eval
import pprint
from parser_main import parser

# Read tokens from file
with open("D:/Mini Compiler/lexer/tokens.txt", "r") as f:
    tokens_str = f.read()
    tokens = ast.literal_eval(tokens_str)  # convert string to list safely

# Parse tokens
parsed_ast = parser(tokens)

pprint.pprint(parsed_ast)

# Save AST to file
with open("D:/Mini Compiler/parser/parserOutput.txt", "w") as f:
    f.write(pprint.pformat(parsed_ast, indent=2))

print("AST successfully written to parserOutput.txt")
