#Job: take a list of tokens and calculate ONE number from it

#Steps, in order:
#   1. Parentheses   : solve the innermost ( ) first
#   2. Variables     : swap each name for its value
#   3. Negatives     : decide if a "-" means "negative"
#   4. Check         : make sure it looks like: number op number op number
#   5. Operators     : * / %  first, then + -, then comparisons

LEVELS = [
    ["*", "/", "%"],
    ["+", "-"],
    ["<", ">", "<=", ">=", "==", "!="],
]
ALL_OPS = ["*", "/", "%", "+", "-", "<", ">", "<=", ">=", "==", "!="]


def format_number(value):
    #14.0 prints as 14, 2.5 prints as 2.5
    if value.is_integer():
        return str(int(value))
    return str(round(value, 10))

def calculate(op, left, right):
    if op == "*":
        return left* right
    if op== "/":
        if right == 0:
            raise ValueError("Cannot divide by zero")
        return left/right
    if op =="%":
        if right == 0:
            raise ValueError("Cannot diide by zero")
        return left % right
    if op =="+":
        return left +right
    if op == "-":
        return left - right
    
    #comparisons give 1 for true and 0 false
    if op == "<":
        result = left < right
    elif op == ">":
        result = left > right
    elif op == "<=":
        result = left <= right
    elif op == ">=":
        result = left >= right
    elif op == "==":
        result = left == right
    else:
        result = left != right
    if result:
        return 1.0
    return 0.0


def evaluate(tokens, variables):
    tokens = list(tokens)               # work on a copy
    if len(tokens) == 0:
        raise ValueError("Nothing to calculate")

    # Step 1: parentheses. The LAST "(" is always the innermost one,
    # and the first ")" after it is its match.
    while True:
        open_pos = -1
        for i in range(len(tokens)):
            if tokens[i] == ["op", "("]:
                open_pos = i
        if open_pos == -1:
            break

        close_pos = -1
        for i in range(open_pos + 1, len(tokens)):
            if tokens[i] == ["op", ")"]:
                close_pos = i
                break
        if close_pos == -1:
            raise ValueError("Missing )")

        inner = tokens[open_pos + 1:close_pos]
        value = evaluate(inner, variables)          # solve the inside
        tokens = tokens[:open_pos] + [["num", value]] + tokens[close_pos + 1:]

    # Step 2: replace variable names with their values
    for i in range(len(tokens)):
        if tokens[i][0] == "name":
            name = tokens[i][1]
            if name not in variables:
                raise ValueError("Unknown variable: " + name)
            tokens[i] = ["num", variables[name]]
        elif tokens[i][0] == "str":
            raise ValueError("Text can only be used inside print")

    # Step 3: negative numbers. A "-" means "negative" when it is at the
    # start, or right after another operator. Go from the END so that
    # "- - 5" works.
    i = len(tokens) - 1
    while i >= 0:
        if tokens[i] == ["op", "-"] and i + 1 < len(tokens) and tokens[i + 1][0] == "num":
            if i == 0 or tokens[i - 1][0] == "op":
                negative = -tokens[i + 1][1]
                tokens = tokens[:i] + [["num", negative]] + tokens[i + 2:]
        i = i - 1

    # Step 4: check the shape: number, op, number, op, number ...
    if len(tokens) % 2 == 0:
        raise ValueError("Expression is incomplete")
    for i in range(len(tokens)):
        if i % 2 == 0 and tokens[i][0] != "num":
            raise ValueError("Expected a number but found " + str(tokens[i][1]))
        if i % 2 == 1 and (tokens[i][0] != "op" or tokens[i][1] not in ALL_OPS):
            raise ValueError("Expected an operator but found " + str(tokens[i][1]))

    # Step 5: apply operators, highest priority first
    for level in LEVELS:
        i = 1
        while i < len(tokens):
            op = tokens[i][1]
            if op in level:
                left = tokens[i - 1][1]
                right = tokens[i + 1][1]
                result = calculate(op, left, right)
                tokens = tokens[:i - 1] + [["num", result]] + tokens[i + 2:]
            else:
                i = i + 2

    return tokens[0][1]

