#Job: turn a string of text into a list of tokens

#Each token is a small list: [kind, value]

TWO_CHAR_OPS = ["==","!=","<=",">="]
ONE_CHAR_OPS = "+-*/%()<>=,"


def tokenize(text):
    tokens = []
    i=0

    while i< len(text):
        ch = text[i]

        if ch ==" " or ch == "\t":
            i+=1  #skips spaces

        elif ch.isdigit() or ch == ".":
            start =i
            while i < len(text) and (text[i].isdigit() or text[i] =="."):
                i+=1
            piece = text[start:i]
            try:
                value = float(piece)
            except ValueError:
                raise ValueError("Bad number: " + piece)
            tokens.append(["num", value])

        elif ch.isalpha() or ch == "_":
            start = i
            while i < len(text) and (text[i].isalnum() or text[i] == "_"):
                i = i + 1
            tokens.append(["name", text[start:i]])
        
        elif ch=='"':
            end = text.find('"', i+1)
            if end == -1:
                raise ValueError("Text is mising its closing quote")
            tokens.append(["str", text[i+1:end]])
            i = end+1

        elif text[i:i + 2] in TWO_CHAR_OPS:
            tokens.append(["op", text[i:i + 2]])
            i = i + 2

        elif ch in ONE_CHAR_OPS:
            tokens.append(["op", ch])
            i = i + 1

        else:
            raise ValueError("Unexpected character: " + ch)
        
    return tokens