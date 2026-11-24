
from itertools import product

def evaluate(expr, assignment):
    return eval(expr, {}, assignment)

def check_entailment(kb, query):
    symbols = set()

    for expr in kb + [query]:
        for ch in expr:
            if ch.isupper():
                symbols.add(ch)

    symbols = sorted(symbols)

    for values in product([False, True], repeat=len(symbols)):
        assignment = dict(zip(symbols, values))

        kb_value = all(evaluate(expr, assignment) for expr in kb)

        if kb_value:
            query_value = evaluate(query, assignment)

            if not query_value:
                print("\nNOT ENTAILED")
                print("Counterexample:", assignment)
                return

    print("\nENTAILED")


# Main program
n = int(input("Enter number of KB statements: "))

kb = []

print("Enter KB statements (use and, or, not):")
for i in range(n):
    kb.append(input(f"Statement {i+1}: "))

query = input("Enter query: ")

check_entailment(kb, query)
