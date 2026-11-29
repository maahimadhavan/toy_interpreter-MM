# Run with:  python tests/run_tests.py
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from lexer import tokenize
from evaluator import evaluate
from runner import run_program

passed = 0
failed = 0


def check(name, actual, expected):
    global passed, failed
    if actual == expected:
        passed = passed + 1
    else:
        failed = failed + 1
        print("FAIL:", name)
        print("   expected:", expected)
        print("   got:     ", actual)


def calc(text):
    return evaluate(tokenize(text), {})


def run(source):
    output = []
    run_program(source, output.append)      # collect printed lines in a list
    return output


def error_of(source):
    try:
        run(source)
    except ValueError as error:
        return str(error)
    return "no error"


# ---- math ----
check("add", calc("2 + 3"), 5.0)
check("precedence", calc("2 + 3 * 4"), 14.0)
check("parentheses", calc("(2 + 3) * 4"), 20.0)
check("nested parens", calc("((1 + 2) * (3 + 4))"), 21.0)
check("division", calc("10 / 4"), 2.5)
check("modulo", calc("17 % 5"), 2.0)
check("negative start", calc("-5 + 2"), -3.0)
check("negative after op", calc("2 * -3"), -6.0)
check("double negative", calc("- - 5"), 5.0)
check("subtract vs negative", calc("5 - 3"), 2.0)
check("comparison true", calc("3 < 5"), 1.0)
check("comparison false", calc("3 == 4"), 0.0)

# ---- tokenizer ----
check("tokens", tokenize("2 + x"), [["num", 2.0], ["op", "+"], ["name", "x"]])
check("two-char op", tokenize("a <= 3")[1], ["op", "<="])

# ---- programs ----
check("variables", run("x = 5\nprint(x * 2)"), ["10"])
check("print mixed", run('x = 3\nprint("x is", x)'), ["x is 3"])
check("if true", run("x = 5\nif x > 3 {\nprint(1)\n}"), ["1"])
check("if false", run("x = 1\nif x > 3 {\nprint(1)\n}"), [])
check("else", run("x = 1\nif x > 3 {\nprint(1)\n} else {\nprint(2)\n}"), ["2"])
check("while", run("n = 3\nwhile n > 0 {\nprint(n)\nn = n - 1\n}"), ["3", "2", "1"])
check("comments and blanks", run("# hi\n\nprint(1)"), ["1"])
check("nested loops", run(
    "i = 0\nwhile i < 2 {\nj = 0\nwhile j < 2 {\nprint(i, j)\nj = j + 1\n}\ni = i + 1\n}"),
    ["0 0", "0 1", "1 0", "1 1"])

# ---- errors ----
check("div by zero", error_of("print(1 / 0)"), "Line 1: Cannot divide by zero")
check("unknown var", error_of("print(y)"), "Line 1: Unknown variable: y")
check("missing paren", error_of("print((1 + 2)"), "Line 1: Missing )")
check("incomplete", error_of("print(5 +)"), "Line 1: Expression is incomplete")
check("line number", error_of("x = 1\nprint(1)\nprint(z)"), "Line 3: Unknown variable: z")
check("unclosed block", error_of("while 1 > 0 {\nprint(1)"), "Line 1: this block is never closed with }")
check("stray brace", error_of("}"), "Line 1: Unexpected }")
check("infinite loop", error_of("while 1 == 1 {\nx = 1\n}"), "Line 1: Loop ran over 100000 times. Is it infinite?")
check("unknown statement", error_of("hello"), "Line 1: Unknown statement: hello")

# ---- example programs ----
def run_file(name):
    path = os.path.join(os.path.dirname(__file__), "..", "examples", name)
    with open(path) as file:
        return run(file.read())

check("countdown", run_file("countdown.toy"), ["5", "4", "3", "2", "1", "Liftoff!"])
check("factorial", run_file("factorial.toy"), ["Factorial of 6 is 720"])
check("primes", run_file("primes.toy"), ["2", "3", "5", "7", "11", "13", "17", "19", "23", "29"])
check("fizzbuzz", run_file("fizzbuzz.toy")[:5], ["1", "2", "Fizz", "4", "Buzz"])
check("fizzbuzz end", run_file("fizzbuzz.toy")[-1], "FizzBuzz")

print(passed, "passed,", failed, "failed")