# reference from CHATGPT

import random
import math

# the given relation given 
# a,b,c,d
# 1,2,3,4
# and - represents negation
clauses = [
    (-1, 4),  # -a V d
    (3, 2),  # c V b
    (-3, -4),  # -c V -d
    (-4, -2),  # -d V -b
    (-1, -4)  # -a V -d
]

num_vars = 4  

T = 500

cooling_rate = 50
# minimum temperature
T_min = 0


def evaluate_solution(solution):
    # Count the number of clauses satisfied by the given solution
    satisfied = 0
    for var1, var2 in clauses:

        if var1 > 0:
            lit1 = solution[var1]
        else:
            lit1 = not solution[-var1]

        if var2 > 0:
            lit2 = solution[var2]
        else:
            lit2 = not solution[-var2]

        if lit1 or lit2:
            satisfied += 1
    return satisfied


def MOVEGEN(solution, var_index):
    # Generate a new solution by flipping the value of the selected variable
    new_solution = solution[:]  # creating copy of the old solution

    new_solution[var_index] = not new_solution[var_index]  # flippping the random index
    return new_solution


def simulated_annealing():
    global T  # T is used globally

    current_solution = [False, True, True, True,
                        True]  # index 0 will not be used ,we do this to simplify the index uses
    current_score = evaluate_solution(current_solution)

    while T > T_min:
        var_to_flip = random.randint(1, num_vars)
        new_solution = MOVEGEN(current_solution, var_to_flip)
        new_score = evaluate_solution(new_solution)

        delta = new_score - current_score

        if delta > 0:
            accept = True  # always accept a better move



        else:
            probability = math.exp(delta / T)
            accept = probability > 0.5

        if accept:
            current_solution = new_solution
            current_score = new_score

        if current_score == len(clauses):
            break

        T = T - cooling_rate

    return current_solution, current_score  # returning a tuple of sol and scoree


def main():
    final_solution, final_score = simulated_annealing()
    if final_score == len(clauses):

        print("satisfying assignment found:")
        for i in range(1, num_vars + 1):
            print(f"{i}: {final_solution[i]}")
    else:

        print("no satisfying assignment found")


if __name__ == "__main__":
    main()
