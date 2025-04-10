from minilang_lexer import tokenize_file

# Input and output file names
input_file = "test.mini"
output_file = "tokens.txt"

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