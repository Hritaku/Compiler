# print textVar // prints variable if it exists, else prints text
# print "Hello" // prints string
# println // prints with newline at the end

from parser_value_sequence import parseValueSequence

def parser_print(tokens, current_index):
    ln = tokens[current_index][0] == "PRINTLN"
    
    current_index += 1  # skip PRINT / PRINTLN

    # while current_index < len(tokens) and tokens[current_index][0] in ["STRING", "IDENTIFIER"]:
    #     token_type, token_value = tokens[current_index]

    #     if token_type == "STRING":
    #         to_print.append({
    #             "content": token_value,
    #             "type": "confirmText"
    #         })
    #     elif token_type == "IDENTIFIER":
    #         to_print.append({
    #             "content": token_value,
    #             "type": "unknown"
    #         })

    #     current_index += 1

        # # skip comma if any
        # if current_index < len(tokens) and tokens[current_index][0] == "COMMA":
        #     current_index += 1

    values,current_index=parseValueSequence(tokens,current_index)


    if ln:
        values.append({
            "content": "\n",
            "type": "confirmText"
        })

    if current_index >= len(tokens) or tokens[current_index][0] != "NEWLINE":
        raise SyntaxError(f"Expected NEWLINE after print statement, got {tokens[current_index] if current_index < len(tokens) else 'EOF'}")

    current_index += 1  # skip NEWLINE

    return {
        "type": "printContent",
        "value": values
    }, current_index



# output format 

# node={
#     type:'printContent',
#     value:[
#         {
#             content:write,
#             type:unknown,confirmText
#         }
#     ]
# }