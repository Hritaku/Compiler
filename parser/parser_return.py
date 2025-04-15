from parser_value_sequence import parseValueSequence

def parser_return(tokens,current_index):
    current_index+=1#skipping return 

    values,current_index=parseValueSequence(tokens,current_index)
    
    return {
        'type':"returnValue",
        'value':values
    },current_index
    