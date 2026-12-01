
import re

def parse(s):
    name, args = s.strip().split("(")
    return name, args.rstrip(")").replace(" ", "").split(",")


def is_var(x):
    return x[0].islower()


def unify(a, b, theta):
    if a[0] != b[0] or len(a[1]) != len(b[1]):
        return None

    theta = theta.copy()

    for x, y in zip(a[1], b[1]):
        x = theta.get(x, x)
        y = theta.get(y, y)

        if x != y:
            if is_var(x):
                theta[x] = y
            elif is_var(y):
                theta[y] = x
            else:
                return None

    return theta


def substitute(f, theta):
    return f[0], [theta.get(x, x) for x in f[1]]


def show(f):
    return f[0] + "(" + ", ".join(f[1]) + ")"


def find_matches(premises, facts):
    subs = [{}]

    for p in premises:
        new_subs = []

        for theta in subs:
            for fact in facts:
                t = unify(substitute(p, theta), fact, theta)
                if t is not None and t not in new_subs:
                    new_subs.append(t)

        subs = new_subs

    return subs


def forward_chain(facts, rules, query):
    known = facts.copy()
    derived = []

    if query in known:
        return True, derived

    changed = True

    while changed:
        changed = False

        for premises, conclusion in rules:
            for theta in find_matches(premises, known):
                new_fact = substitute(conclusion, theta)

                if new_fact not in known:
                    known.append(new_fact)
                    derived.append(new_fact)
                    print("Derived:", show(new_fact))
                    changed = True

                if query == new_fact:
                    return True, derived

    return query in known, derived


# Main program
print("FORWARD REASONING")

n = int(input("Number of facts: "))
facts = [parse(input()) for _ in range(n)]

n = int(input("Number of rules: "))
rules = []

for i in range(n):
    left, right = input().replace(" ", "").split("->")
    premises = [parse(x) for x in left.split("&")]
    conclusion = parse(right)
    rules.append((premises, conclusion))

query = parse(input("Query: "))

print("\nResult:")
proved, derived = forward_chain(facts, rules, query)

if proved:
    print("PROVED")
    if not derived:
        print("Already present in facts.")
else:
    print("NOT PROVED")
