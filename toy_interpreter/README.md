# Toy Interpreter

A small programming language and the interpreter that runs it, built from scratch
in Python. It has a tokenizer, an expression evaluator, variables, `if`/`else`,
and `while` loops, and it does not use `eval` or `exec`.

## Why I built this

[Write 2 to 3 sentences in your own words. What made you want to build a
programming language? What did you want to learn?]

## Quick start

Requires Python 3. No libraries needed.

```bash
# Run an example program
python3 main.py examples/countdown.toy

# Type one line at a time
python3 main.py

# Run the tests
python3 tests/run_tests.py
```

## Sample output

`examples/countdown.toy`:

```
n = 5
while n > 0 {
    print(n)
    n = n - 1
}
print("Liftoff!")
```

Output:

```
5
4
3
2
1
Liftoff!
```

## The language

```
# This is a comment
x = 5                      # variables
y = (x + 3) * -2           # math: + - * / %  and parentheses
print(x, "and", y)         # print numbers and text, separated by commas

if x > 3 {                 # comparisons: < > <= >= == !=
    print("big")
} else {
    print("small")
}

while x > 0 {
    x = x - 1
}
```

### Rules

- Put a space after `if` and `while`.
- Lines starting `if` or `while` must end with `{`.
- Each closing `}` goes on its own line, or as `} else {`.
- Comparisons return `1` (true) or `0` (false).
- Comments start with `#` and must be on their own line.

## How it works

```
text  -->  tokenize()  -->  evaluate()  -->  answer
              lexer.py       evaluator.py

program  -->  runner.py runs it line by line, handling blocks
```

1. **Tokenizing** (`lexer.py`): `x = 12 + 3` becomes
   `[["name","x"], ["op","="], ["num",12.0], ["op","+"], ["num",3.0]]`.
2. **Evaluating** (`evaluator.py`): solves parentheses first, swaps variables for
   their values, handles negative numbers, then applies operators in priority
   order (`* / %`, then `+ -`, then comparisons).
3. **Running** (`runner.py`): executes a program line by line. For blocks, it finds
   the matching `}` by counting how deeply nested it is, then runs the lines inside.

## Project structure

```
toy-interpreter/
├── main.py            # runs a file, or lets you type lines
├── lexer.py           # text -> tokens
├── evaluator.py       # tokens -> one number
├── runner.py          # print, assignment, if/else, while, line numbers in errors
├── examples/
│   ├── countdown.toy
│   ├── factorial.toy
│   ├── fizzbuzz.toy
│   └── primes.toy
└── tests/
    └── run_tests.py   # 36 tests for math, programs, and error messages
```

## Error messages

Errors tell you the line number and what went wrong:

```
Error: Line 3: Unknown variable: z
Error: Line 1: Cannot divide by zero
Error: Line 1: this block is never closed with }
```

## Design decisions

- **Curly braces for blocks.** [Why did you pick `{ }` instead of indentation?]
- **Comparisons return 1 or 0.** [Why not True/False?]
- **Loop limit of 100,000.** It stops a program with an accidental infinite loop
  from freezing the computer. [Is that a good number? What would you change?]
- **No `eval`.** Everything is parsed and evaluated by hand, so the language's
  rules are mine and not Python's.

## What was hard

- **A missing symbol in the tokenizer.** Assignment failed with "Unexpected
  character: =" because `=` was missing from the list of known symbols. It taught
  me how the tokenizer decides what is valid before anything else runs.
- [Add 2 to 3 more problems you ran into and how you fixed them.]

## What I built vs. what Python provides

I wrote the tokenizer, order of operations, parentheses, negative numbers,
variable scope, block matching, and error handling myself. I rely on Python for
the actual arithmetic, converting text to numbers (`float`), and data structures
like lists and dictionaries, the same way any interpreter relies on its host
language.

## Limitations

- No functions yet.
- No `else if`, `and`, `or`, or `not`.
- No user input.
- Numbers are all floats, so very large or very precise values can lose accuracy.

## Ideas for next steps

- [ ] `else if`
- [ ] `and`, `or`, `not`
- [ ] A `for` loop
- [ ] Reading input from the user
- [ ] Functions with parameters and their own scope
- [ ] Replace the token-list approach with a parse tree
