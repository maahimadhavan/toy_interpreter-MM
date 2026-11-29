#Job: run a whole program, line by line, including if/ else/ while

from lexer import tokenize
from evaluator import evaluate, format_number

KEYWORDS = ["print", "if", "while", "else"]
MAX_LOOPS = 100000


def clean_source(source):
    # Turn the program text into a list of [line_number, text],
    # skipping blank lines and # comments.
    lines = []
    number = 0
    for raw in source.split("\n"):
        number = number + 1
        text = raw.strip()
        if text != "" and not text.startswith("#"):
            lines.append([number, text])
    return lines


def find_block_end(lines, start):
    # lines[start] ends with "{". Find the line that closes it.
    # Blocks can be nested, so we count how deep we are.
    depth = 1
    for i in range(start + 1, len(lines)):
        text = lines[i][1]
        if text.startswith("}"):
            depth = depth - 1
            if depth == 0:
                return i
        if text.endswith("{"):
            depth = depth + 1
    raise ValueError("Line " + str(lines[start][0]) + ": this block is never closed with }")


def get_condition(text, word):
    # "while x > 0 {"  ->  "x > 0"
    if not text.endswith("{"):
        raise ValueError("Expected { at the end of the " + word + " line")
    condition = text[len(word):-1].strip()
    if condition == "":
        raise ValueError("Missing condition after " + word)
    return condition


def split_on_commas(tokens):
    # Splits print arguments at commas, but ignores commas inside ( ).
    parts = []
    current = []
    depth = 0
    for token in tokens:
        if token == ["op", "("]:
            depth = depth + 1
        if token == ["op", ")"]:
            depth = depth - 1
        if token == ["op", ","] and depth == 0:
            parts.append(current)
            current = []
        else:
            current.append(token)
    parts.append(current)
    return parts


def do_print(text, variables, out):
    inner = text[6:-1]                       # remove  print(  and  )
    tokens = tokenize(inner)
    if len(tokens) == 0:
        out("")
        return
    pieces = []
    for part in split_on_commas(tokens):
        if len(part) == 1 and part[0][0] == "str":
            pieces.append(part[0][1])
        else:
            pieces.append(format_number(evaluate(part, variables)))
    out(" ".join(pieces))


def run_one(lines, i, variables, out):
    # Runs the statement at lines[i]. Returns the index of the NEXT line to run.
    text = lines[i][1]
    first = text.split(" ")[0]

    if text.startswith("}"):
        raise ValueError("Unexpected }")

    # ---- while ----
    if first == "while":
        condition = tokenize(get_condition(text, "while"))
        close = find_block_end(lines, i)
        if lines[close][1] != "}":
            raise ValueError("A while block must end with a plain }")
        count = 0
        while evaluate(condition, variables) != 0:
            count = count + 1
            if count > MAX_LOOPS:
                raise ValueError("Loop ran over 100000 times. Is it infinite?")
            run_lines(lines, i + 1, close, variables, out)
        return close + 1

    # ---- if / else ----
    if first == "if":
        condition = tokenize(get_condition(text, "if"))
        is_true = evaluate(condition, variables) != 0
        close = find_block_end(lines, i)
        if is_true:
            run_lines(lines, i + 1, close, variables, out)

        if lines[close][1] == "} else {":
            else_close = find_block_end(lines, close)
            if lines[else_close][1] != "}":
                raise ValueError("An else block must end with a plain }")
            if not is_true:
                run_lines(lines, close + 1, else_close, variables, out)
            return else_close + 1
        if lines[close][1] == "}":
            return close + 1
        raise ValueError("An if block must end with } or } else {")

    # ---- print ----
    if text.startswith("print(") and text.endswith(")"):
        do_print(text, variables, out)
        return i + 1

    # ---- assignment:  name = expression ----
    tokens = tokenize(text)
    if len(tokens) >= 2 and tokens[0][0] == "name" and tokens[1] == ["op", "="]:
        name = tokens[0][1]
        if name in KEYWORDS:
            raise ValueError(name + " is a reserved word and can't be a variable")
        variables[name] = evaluate(tokens[2:], variables)
        return i + 1

    raise ValueError("Unknown statement: " + text)


def run_lines(lines, start, end, variables, out):
    # Runs lines[start] up to (not including) lines[end].
    i = start
    while i < end:
        number = lines[i][0]
        try:
            i = run_one(lines, i, variables, out)
        except ValueError as error:
            message = str(error)
            if message.startswith("Line "):
                raise                          # already has a line number
            raise ValueError("Line " + str(number) + ": " + message)


def run_program(source, out=print):
    variables = {}
    lines = clean_source(source)
    run_lines(lines, 0, len(lines), variables, out)


def run_repl_line(text, variables, out=print):
    # For typing one line at a time. A bare expression like  2 + 3  prints its value.
    tokens = tokenize(text)
    first = text.split(" ")[0]
    is_assignment = len(tokens) >= 2 and tokens[0][0] == "name" and tokens[1] == ["op", "="]
    if is_assignment or first in KEYWORDS or text.startswith("print("):
        run_lines([[1, text]], 0, 1, variables, out)
    else:
        out(format_number(evaluate(tokens, variables)))