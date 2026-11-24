
import heapq

def a_star(graph, heuristic, start, goal):

    if start not in graph or goal not in graph:
        print("Invalid start or goal node")
        return

    pq = [(heuristic[start], 0, start)]
    cost = {start: 0}
    parent = {start: None}

    while pq:
        f, g, current = heapq.heappop(pq)

        if current == goal:
            path = []
            node = goal

            while node is not None:
                path.append(node)
                node = parent[node]

            path.reverse()
            print("Path:", " -> ".join(path))
            print("Total Cost:", g)
            return

        if g > cost[current]:
            continue

        for neighbour, weight in graph[current].items():
            new_cost = g + weight

            if neighbour not in cost or new_cost < cost[neighbour]:
                cost[neighbour] = new_cost
                parent[neighbour] = current
                new_f = new_cost + heuristic[neighbour]
                heapq.heappush(pq, (new_f, new_cost, neighbour))

    print("No path exists")


# Base graph
graph = {
    'A': {'B': 1, 'C': 2, 'H': 7},
    'B': {'D': 4, 'E': 6},
    'C': {'F': 3, 'G': 2},
    'D': {'E': 7},
    'E': {},
    'F': {'H': 1},
    'G': {'H': 2},
    'H': {}
}

heuristic = {
    'A': 5, 'B': 3, 'C': 4, 'D': 2,
    'E': 6, 'F': 3, 'G': 1, 'H': 0
}

start = input("Enter start node: ").upper()
goal = input("Enter goal node: ").upper()

a_star(graph, heuristic, start, goal)
