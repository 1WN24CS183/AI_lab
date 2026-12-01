
import math

def alpha_beta(tree, depth, alpha, beta, maximizing):

    # If leaf node is reached
    if not isinstance(tree, list):
        return tree

    if maximizing:
        best = -math.inf

        for child in tree:
            value = alpha_beta(child, depth + 1, alpha, beta, False)

            best = max(best, value)
            alpha = max(alpha, best)

            # Alpha-Beta pruning
            if alpha >= beta:
                break

        return best

    else:
        best = math.inf

        for child in tree:
            value = alpha_beta(child, depth + 1, alpha, beta, True)

            best = min(best, value)
            beta = min(beta, best)

            # Alpha-Beta pruning
            if beta <= alpha:
                break

        return best


# Main program
print("ALPHA-BETA PRUNING")

n = int(input("Enter number of child nodes of root: "))

tree = []

for i in range(n):
    count = int(input(f"Enter number of leaf nodes in branch {i+1}: "))

    values = []

    for j in range(count):
        value = int(input(f"Enter value {j+1} of branch {i+1}: "))
        values.append(value)

    tree.append(values)

result = alpha_beta(tree, 0, -math.inf, math.inf, True)

print("\nOptimal Value:", result)
