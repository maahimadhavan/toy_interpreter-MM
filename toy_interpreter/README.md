# Toy Interpreter

A small programming language and the interpreter that runs it, built from scratch
in Python. It has a tokenizer, an expression evaluator, variables, `if`/`else`,
and `while` loops. It does not use `eval` or `exec`, so every rule of the language
is implemented by hand.

## Why I built this

My earlier projects (a health app and a URL risk rater) used tools that hide how
code actually runs. I wanted to understand what happens underneath: how a line of
text like `2 + 3 * 4` becomes the number 14. So I designed a tiny programming
language and wrote the interpreter for it, using only basic Python (functions,
lists, dictionaries, and loops).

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

## Testing

`tests/run_tests.py` has 36 checks covering math and operator order, parentheses,
negative numbers, variables, `if`/`else`, `while`, nested loops, every error
message, and the output of each example program. All of them pass.

## Design decisions

- **Curly braces for blocks.** With braces, a block's end is a visible `}` that can
  be found by counting opening and closing lines. Python-style indentation would
  have meant tracking whitespace levels, which is more error-prone to write by hand.
- **Comparisons return 1 or 0.** The language has only one kind of value, a number,
  so conditions can go through the same evaluator as math. An `if` just checks
  whether the result is not zero.
- **Operator priority lives in one list.** The `LEVELS` list in `evaluator.py`
  defines the order of operations, so adding an operator means adding it to the
  right group.
- **Loop limit of 100,000.** It stops an accidental infinite loop from freezing
  the computer and reports a clear error instead.
- **Tokens are small lists, `[kind, value]`.** This keeps the code simple and makes
  it easy to print and inspect at every stage while debugging.

## Challenges and how I solved them

- **A missing symbol broke assignment.** Running `n = 5` gave "Unexpected character:
  =" because `=` was missing from the tokenizer's list of known symbols. The
  tokenizer rejects anything it does not recognize before the rest of the program
  runs, so a single missing character in one list broke every assignment. Adding it
  fixed the problem and taught me how strictly the stages depend on each other.
- **Order of operations.** `2 + 3 * 4` must give 14, not 20. I solved it with a
  list of priority levels: for each level, scan the operators, calculate one, and
  collapse `left op right` into a single token. After a collapse the list gets
  shorter, so the scan position must not move forward, or an operator gets skipped.
- **Minus: subtract or negative?** In `5 - 3` the `-` subtracts, but in `2 * -3` it
  makes a number negative. The rule I used: a `-` is a negative sign if it is the
  first token or comes right after another operator. I process the tokens from the
  end backward so that `- - 5` correctly becomes 5.
- **Two-character operators.** If the tokenizer checks single characters first, `<=`
  gets split into `<` and `=`. The two-character check has to come first.
- **Nested blocks and `else`.** Finding the `}` that matches a `{` is harder when
  blocks sit inside blocks. I count depth: a line starting with `}` lowers it, a line
  ending with `{` raises it, and the block ends when it returns to zero. The line
  `} else {` does both, so it correctly closes the `if` part and opens the `else` part.
- **Error line numbers.** A `while` inside an `if` means an error can bubble up
  through several levels, and the first version could add the line number more than
  once. Now an error that already starts with "Line" is passed up unchanged.
- **Infinite loops.** `while 1 == 1 { }` would run forever. A counter now stops any
  loop after 100,000 passes.

## What I built vs. what Python provides

I wrote the tokenizer, order of operations, parentheses, negative numbers,
variable lookup, block matching, and error handling myself. I rely on Python for
the actual arithmetic, converting text to numbers (`float`), and data structures
like lists and dictionaries, the same way any interpreter relies on its host
language.

## Limitations

- No functions yet.
- No `else if`, `and`, `or`, or `not`.
- No user input.
- Numbers are all floats, so very large or very precise values can lose accuracy.
- Comments must be on their own line.

## Ideas for next steps

- [ ] `else if`
- [ ] `and`, `or`, `not`
- [ ] A `for` loop
- [ ] Reading input from the user
- [ ] Functions with parameters and their own scope
- [ ] Replace the token-list approach with a parse tree
