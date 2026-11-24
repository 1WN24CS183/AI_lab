
def resolve(c1, c2):
    resolvents = set()

    for literal in c1:
        opposite = literal[1:] if literal.startswith("~") else "~" + literal

        if opposite in c2:
            new_clause = (c1 - {literal}) | (c2 - {opposite})

            # Remove tautological clauses
            if not any(
                ("~" + x if not x.startswith("~") else x[1:])
                in new_clause
                for x in new_clause
            ):
                resolvents.add(frozenset(new_clause))

    return resolvents


def prove_resolution(kb, query):
    clauses = set()

    # Convert implications into CNF
    for expr in kb:
        expr = expr.replace(" ", "")

        if "->" in expr:
            p, q = expr.split("->")
            clauses.add(frozenset(["~" + p, q]))

        elif "or" in expr.lower():
            parts = expr.split("or")
            clause = set(parts)
            clauses.add(frozenset(clause))

        else:
            clauses.add(frozenset([expr]))

    # Add negation of query
    query = query.strip()
    negated = query[1:] if query.startswith("~") else "~" + query
    clauses.add(frozenset([negated]))

    # Resolution
    while True:
        new_clauses = set()
        clause_list = list(clauses)

        for i in range(len(clause_list)):
            for j in range(i + 1, len(clause_list)):
                resolvents = resolve(clause_list[i], clause_list[j])

                if frozenset() in resolvents:
                    print("PROVED")
                    return

                new_clauses.update(resolvents)

        if new_clauses.issubset(clauses):
            print("NOT PROVED")
            return

        clauses.update(new_clauses)


# Main program
n = int(input("Enter number of KB statements: "))

kb = []
print("Enter KB statements (use ->, or, ~):")

for i in range(n):
    kb.append(input(f"Statement {i+1}: "))

query = input("Enter query: ")

prove_resolution(kb, query)
