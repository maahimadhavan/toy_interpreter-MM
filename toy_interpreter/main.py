#this file runs the program

import sys
from runner import run_program, run_repl_line


def repl():
    variables = {}
    print("Toy language. Type quit to exit. (if/while blocks need a file.)")
    while True:
        line = input("> ").strip()
        if line == "quit":
            break
        if line == "":
            continue
        try:
            run_repl_line(line, variables)
        except ValueError as error:
            print("Error:", error)


def main():
    if len(sys.argv) > 1:
        try:
            with open(sys.argv[1]) as file:
                source = file.read()
        except FileNotFoundError:
            print("Could not find the file:", sys.argv[1])
            return
        try:
            run_program(source)
        except ValueError as error:
            print("Error:", error)
    else:
        repl()


main()