from minilang_lexer import tokenize_file
import os

# Get the directory where this script is located
script_dir = os.path.dirname(os.path.abspath(__file__))

# Input and output file names
input_file = os.path.join(script_dir, "test.mini")
output_file = os.path.join(script_dir, "tokens.txt")

print(input_file)

# Run the lexer
print(f"Processing {input_file}...")
tokens = tokenize_file(input_file, output_file)

if tokens:
    print("\nGenerated Tokens:")
    for token_type, token_value in tokens:
        print(f"{token_type}: {token_value}")
    print(f"\nTokens saved to {output_file}")
else:
    print("Error during tokenization") 