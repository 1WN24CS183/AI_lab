
import re

# Tokenizer
def tokenize(s):
    s = re.sub(r'\bAND\b', '∧', s, flags=re.I)
    s = re.sub(r'\bOR\b', '∨', s, flags=re.I)
    s = re.sub(r'\bNOT\b', '¬', s, flags=re.I)
    s = s.replace('<->', '↔').replace('->', '→')
    pattern = r'↔|→|∀|∃|¬|~|!|∧|&|∨|\||[A-Za-z_]\w*|\d+|[(),]'
    tokens = re.findall(pattern, s)
    return tokens


# Parser
class Parser:
    def __init__(self, tokens):
        self.t = tokens
        self.i = 0

    def peek(self):
        return self.t[self.i] if self.i < len(self.t) else None

    def take(self):
        x = self.peek()
        self.i += 1
        return x

    def parse(self):
        result = self.iff()
        if self.peek() is not None:
            raise ValueError("Unexpected token: " + self.peek())
        return result

    def iff(self):
        a = self.imp()
        while self.peek() == '↔':
            self.take()
            a = ('iff', a, self.imp())
        return a

    def imp(self):
        a = self.disjunction()
        if self.peek() == '→':
            self.take()
            return ('imp', a, self.imp())
        return a

    def disjunction(self):
        a = self.conjunction()
        while self.peek() in ('∨', '|'):
            self.take()
            a = ('or', a, self.conjunction())
        return a

    def conjunction(self):
        a = self.unary()
        while self.peek() in ('∧', '&'):
            self.take()
            a = ('and', a, self.unary())
        return a

    def unary(self):
        t = self.peek()

        if t in ('¬', '~', '!'):
            self.take()
            return ('not', self.unary())

        if t in ('∀', '∃'):
            q = self.take()
            var = self.take()
            if not re.fullmatch(r'[A-Za-z_]\w*', var or ''):
                raise ValueError("Invalid quantified variable")
            return (q, var, self.unary())

        if t == '(':
            self.take()
            a = self.iff()
            if self.take() != ')':
                raise ValueError("Missing closing parenthesis")
            return a

        if t is None or not re.fullmatch(r'[A-Za-z_]\w*', t):
            raise ValueError("Invalid expression")

        name = self.take()
        args = []

        if self.peek() == '(':
            self.take()
            if self.peek() != ')':
                args.append(self.take())
                while self.peek() == ',':
                    self.take()
                    args.append(self.take())
            if self.take() != ')':
                raise ValueError("Missing closing parenthesis")

        return ('atom', name, args)


# Step 1: Eliminate implications and biconditionals
def eliminate(f):
    op = f[0]

    if op in ('atom',):
        return f

    if op == 'not':
        return ('not', eliminate(f[1]))

    if op in ('∀', '∃'):
        return (op, f[1], eliminate(f[2]))

    a = eliminate(f[1])
    b = eliminate(f[2])

    if op == 'imp':
        return ('or', ('not', a), b)

    if op == 'iff':
        return (
            'and',
            ('or', ('not', a), b),
            ('or', ('not', b), a)
        )

    return (op, a, b)


# Step 2: Move negations inward
def nnf(f):
    op = f[0]

    if op == 'not':
        a = f[1]

        if a[0] == 'not':
            return nnf(a[1])

        if a[0] == 'and':
            return ('or', nnf(('not', a[1])),
                    nnf(('not', a[2])))

        if a[0] == 'or':
            return ('and', nnf(('not', a[1])),
                    nnf(('not', a[2])))

        if a[0] == '∀':
            return ('∃', a[1], nnf(('not', a[2])))

        if a[0] == '∃':
            return ('∀', a[1], nnf(('not', a[2])))

        return f

    if op in ('∀', '∃'):
        return (op, f[1], nnf(f[2]))

    if op in ('and', 'or'):
        return (op, nnf(f[1]), nnf(f[2]))

    return f


# Step 3: Standardize variables apart
def standardize(f):
    used = set()

    def rename(node, env):
        op = node[0]

        if op == 'atom':
            return ('atom', node[1],
                    [env.get(x, x) for x in node[2]])

        if op == 'not':
            return ('not', rename(node[1], env))

        if op in ('and', 'or'):
            return (op, rename(node[1], env),
                    rename(node[2], env))

        if op in ('∀', '∃'):
            old = node[1]
            new = old
            count = 1

            while new in used:
                new = old + str(count)
                count += 1

            used.add(new)
            new_env = env.copy()
            new_env[old] = new

            return (op, new, rename(node[2], new_env))

        return node

    return rename(f, {})


# Step 4: Move quantifiers to the front
def prenex(f):
    op = f[0]

    if op in ('∀', '∃'):
        prefix, matrix = prenex(f[2])
        return [(op, f[1])] + prefix, matrix

    if op in ('and', 'or'):
        p1, a = prenex(f[1])
        p2, b = prenex(f[2])
        return p1 + p2, (op, a, b)

    return [], f


# Substitute a variable with a Skolem term
def substitute(f, var, term):
    op = f[0]

    if op == 'atom':
        args = [term if x == var else x for x in f[2]]
        return ('atom', f[1], args)

    if op == 'not':
        return ('not', substitute(f[1], var, term))

    if op in ('and', 'or'):
        return (op, substitute(f[1], var, term),
                substitute(f[2], var, term))

    return f


# Step 5: Skolemization
def skolemize(prefix, matrix):
    universals = []
    count = 0

    for q, var in prefix:
        if q == '∀':
            universals.append(var)

        else:
            count += 1

            if universals:
                term = 'f' + str(count) + '(' + ', '.join(universals) + ')'
            else:
                term = 'c' + str(count)

            matrix = substitute(matrix, var, term)

    return matrix


# Step 6: Distribute OR over AND
def distribute(a, b):
    if a[0] == 'and':
        return (
            'and',
            distribute(a[1], b),
            distribute(a[2], b)
        )

    if b[0] == 'and':
        return (
            'and',
            distribute(a, b[1]),
            distribute(a, b[2])
        )

    return ('or', a, b)


def make_cnf(f):
    op = f[0]

    if op == 'and':
        return ('and', make_cnf(f[1]), make_cnf(f[2]))

    if op == 'or':
        a = make_cnf(f[1])
        b = make_cnf(f[2])
        return distribute(a, b)

    return f


# Step 7: Simplify and display expression
def display(f, parent=0):
    op = f[0]

    if op == 'atom':
        args = ', '.join(f[2])
        return f[1] + ('(' + args + ')' if f[2] else '')

    if op == 'not':
        return '¬' + display(f[1], 3)

    if op == 'and':
        s = display(f[1], 2) + ' ∧ ' + display(f[2], 2)
        return '(' + s + ')' if parent > 2 else s

    if op == 'or':
        s = display(f[1], 1) + ' ∨ ' + display(f[2], 1)
        return '(' + s + ')' if parent > 1 else s

    return ''


# Main CNF conversion
def convert_to_cnf(expression):
    tokens = tokenize(expression)

    f = Parser(tokens).parse()

    f = eliminate(f)
    f = nnf(f)
    f = standardize(f)

    prefix, matrix = prenex(f)

    matrix = skolemize(prefix, matrix)
    matrix = make_cnf(matrix)

    return display(matrix)


# Main program
print("FIRST-ORDER LOGIC TO CNF CONVERSION")
print("-----------------------------------")

try:
    expression = input("Enter FOL expression: ")

    result = convert_to_cnf(expression)

    print("\nConjunctive Normal Form (CNF):")
    print(result)

except Exception as e:
    print("\nInvalid expression:", e)
