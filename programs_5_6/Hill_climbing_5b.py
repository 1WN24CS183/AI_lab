
def hill_climbing(graph, values, initial_state):

    if initial_state not in graph or initial_state not in values:
        print("Invalid initial state")
        return

    current = initial_state

    while graph[current]:
        best = current

        for neighbour in graph[current]:
            if neighbour not in values:
                continue

            if values[neighbour] > values[best]:
                best = neighbour

        if best == current:
            break

        current = best

    print("Final State:", current)
    print("Value:", values[current])


# Input graph
print("Enter edges: Node Neighbour1 Neighbour2")
print("Example: A B C means A has neighbours B and C")

graph = {}

edges = input("Enter edges: ")

for edge in edges.split(','):
    parts = edge.split()
    node = parts[0].upper()
    graph[node] = [n.upper() for n in parts[1:]]

for neighbours in graph.values():
    for node in neighbours:
        graph.setdefault(node, [])

print("Enter evaluation values: Node Value")
print("Example: A 2, B 4 means value of A=2, B=4")

values = {}

for item in input("Enter values: ").split(','):
    node, value = item.split()
    values[node.upper()] = float(value)

initial_state = input("Enter initial state: ").upper()

hill_climbing(graph, values, initial_state)
