
def parse(expr):
    expr = expr.strip()

    if "(" not in expr:
        return expr

    name, args = expr.split("(", 1)
    args = args[:-1]

    parts = []
    depth = 0
    start = 0

    for i, ch in enumerate(args):
        if ch == "(":
            depth += 1
        elif ch == ")":
            depth -= 1
        elif ch == "," and depth == 0:
            parts.append(args[start:i].strip())
            start = i + 1

    parts.append(args[start:].strip())

    return (name.strip(), [parse(x) for x in parts])


def is_variable(term):
    return isinstance(term, str) and term.islower() and term not in {"a", "b", "c"}


def apply(term, subst):
    if isinstance(term, str):
        while term in subst:
            term = subst[term]
        return term

    return (term[0], [apply(x, subst) for x in term[1]])


def occurs(var, term, subst):
    term = apply(term, subst)

    if term == var:
        return True

    if isinstance(term, tuple):
        return any(occurs(var, x, subst) for x in term[1])

    return False


def unify(t1, t2, subst):
    t1 = apply(t1, subst)
    t2 = apply(t2, subst)

    if t1 == t2:
        return True

    if is_variable(t1):
        if occurs(t1, t2, subst):
            return False
        subst[t1] = t2
        return True

    if is_variable(t2):
        if occurs(t2, t1, subst):
            return False
        subst[t2] = t1
        return True

    if isinstance(t1, tuple) and isinstance(t2, tuple):
        if t1[0] != t2[0] or len(t1[1]) != len(t2[1]):
            return False

        for a, b in zip(t1[1], t2[1]):
            if not unify(a, b, subst):
                return False

        return True

    return False


def display(term):
    if isinstance(term, tuple):
        return term[0] + "(" + ", ".join(
            display(x) for x in term[1]
        ) + ")"
    return term


# Main program
n = int(input("Enter number of expressions: "))

expressions = []

for i in range(n):
    expr = input(f"Enter expression {i+1}: ")
    expressions.append(parse(expr))

subst = {}
success = True

for i in range(1, n):
    if not unify(expressions[0], expressions[i], subst):
        success = False
        break

if success:
    print("\nMGU: θ =", end=" ")
    if subst:
        print("{", end="")
        print(", ".join(
            f"{k} / {display(v)}" for k, v in subst.items()
        ), end="")
        print("}")
    else:
        print("{}")

    print("Result: Unification successful.")
else:
    print("\nExpected Result: FAILURE.")
