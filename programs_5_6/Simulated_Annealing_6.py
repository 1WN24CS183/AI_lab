
import random
import math

def objective(x):
    return (x - 3) ** 2


def simulated_annealing(initial_state, temperature,
                        cooling_rate, min_temperature,
                        max_iterations, seed):

    random.seed(seed)

    current = initial_state
    best = current

    current_cost = objective(current)
    best_cost = current_cost

    for i in range(max_iterations):

        if temperature <= min_temperature:
            break

        # Generate neighbouring state
        candidate = current + random.uniform(-1, 1)
        candidate_cost = objective(candidate)

        delta = candidate_cost - current_cost

        # Accept or reject candidate
        if delta < 0:
            accept = True
        else:
            probability = math.exp(-delta / temperature)
            accept = random.random() < probability

        if accept:
            current = candidate
            current_cost = candidate_cost

        if current_cost < best_cost:
            best = current
            best_cost = current_cost

        temperature *= cooling_rate

    print("Best State (x):", round(best, 6))
    print("Minimum Function Value:", round(best_cost, 8))


# Input
initial_state = float(input("Enter initial state: "))
temperature = float(input("Enter initial temperature: "))
cooling_rate = float(input("Enter cooling rate: "))
min_temperature = float(input("Enter minimum temperature: "))
max_iterations = int(input("Enter maximum iterations: "))
seed = int(input("Enter random seed: "))

simulated_annealing(
    initial_state, temperature, cooling_rate,
    min_temperature, max_iterations, seed
)
