import sys
from tokenizer import tokenize
from parser import Parser
from codegen import generate_code

def main():
    if len(sys.argv) != 2:
        print("Usage: python main.py <source_file>")
        return

    source_file = sys.argv[1]

    try:
        with open(source_file, 'r') as f:
            code = f.read()

        tokens = tokenize(code)
        parser = Parser(tokens)
        ast = parser.parse()
        output_code = generate_code(ast)

        with open('out.py', 'w') as out_file:
            out_file.write(output_code)

        print("✅ Code generated in out.py")
        print("➡️  Run it with: python out.py")

    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    main()
