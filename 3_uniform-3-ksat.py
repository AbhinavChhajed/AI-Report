import random
import time
import itertools

# ==============================================================================
# 1. UNIFORM RANDOM 3-SAT PROBLEM GENERATOR
# ==============================================================================
def generate_3sat_problem(n, m):
    """
    Generates a uniform random 3-SAT problem, ensuring all variables are used.
    Args:
        n (int): The number of variables.
        m (int): The number of clauses.
    Returns:
        list: A list of clauses, or None if impossible (m*3 < n).
    """
    k = 3
    if m * k < n:
        print("Error: Impossible to use all variables.")
        return None

    formula = []
    all_variables = list(range(1, n + 1))
    
    # Phase 1: Guaranteed Inclusion
    vars_to_place = all_variables.copy()
    random.shuffle(vars_to_place)
    
    clauses_made = 0
    while vars_to_place and clauses_made < m:
        num_to_take = min(k, len(vars_to_place))
        guaranteed_vars = vars_to_place[:num_to_take]
        vars_to_place = vars_to_place[num_to_take:]

        clause_vars = guaranteed_vars
        remaining_slots = k - len(clause_vars)
        if remaining_slots > 0:
            pool = [v for v in all_variables if v not in clause_vars]
            fill_vars = random.sample(pool, remaining_slots)
            clause_vars.extend(fill_vars)

        clause = [var * random.choice([-1, 1]) for var in clause_vars]
        formula.append(clause)
        clauses_made += 1

    # Phase 2: Random Fill
    for _ in range(m - len(formula)):
        random_clause_vars = random.sample(all_variables, k)
        clause = [var * random.choice([-1, 1]) for var in random_clause_vars]
        formula.append(clause)

    random.shuffle(formula)
    return formula

# ==============================================================================
# 2. HEURISTIC FUNCTIONS
# ==============================================================================
def evaluate(formula, assignment):
    """Checks if a clause is satisfied by a given assignment."""
    for clause in formula:
        clause_satisfied = False
        for literal in clause:
            var_index = abs(literal) - 1
            var_value = assignment[var_index]
            if (literal > 0 and var_value) or (literal < 0 and not var_value):
                clause_satisfied = True
                break
        if not clause_satisfied:
            return False
    return True

def h1_unsatisfied_clauses(formula, assignment):
    """Heuristic 1: Counts the number of unsatisfied clauses (goal: minimize to 0)."""
    count = 0
    for clause in formula:
        clause_satisfied = False
        for literal in clause:
            var_index = abs(literal) - 1
            if (literal > 0 and assignment[var_index]) or \
               (literal < 0 and not assignment[var_index]):
                clause_satisfied = True
                break
        if not clause_satisfied:
            count += 1
    return count

def h2_unsatisfied_weighted(formula, assignment):
    """
    Heuristic 2: Unsatisfied clauses, with a small penalty for having more 
    variables set to True. This encourages sparser solutions.
    """
    unsatisfied_count = h1_unsatisfied_clauses(formula, assignment)
    true_penalty = sum(1 for var in assignment if var) * 0.01
    return unsatisfied_count + true_penalty

# ==============================================================================
# 3. NEIGHBORHOOD FUNCTIONS (FOR VND)
# ==============================================================================
def get_neighborhood_1_flip(assignment):
    """N1: Generates all neighbors by flipping one variable."""
    for i in range(len(assignment)):
        neighbor = assignment[:]
        neighbor[i] = not neighbor[i]
        yield neighbor

def get_neighborhood_2_flip(assignment):
    """N2: Generates all neighbors by flipping two variables."""
    for i, j in itertools.combinations(range(len(assignment)), 2):
        neighbor = assignment[:]
        neighbor[i] = not neighbor[i]
        neighbor[j] = not neighbor[j]
        yield neighbor

def get_neighborhood_adjacent_flip(assignment):
    """N3: Generates neighbors by flipping two adjacent variables."""
    n = len(assignment)
    for i in range(n):
        j = (i + 1) % n
        neighbor = assignment[:]
        neighbor[i] = not neighbor[i]
        neighbor[j] = not neighbor[j]
        yield neighbor

# ==============================================================================
# 4. SEARCH ALGORITHMS
# ==============================================================================

MAX_ITER = 1000

# FIX: Added 'n' as a parameter to correctly size the initial assignment.
def hill_climbing(formula, heuristic, n):
    # FIX: Use the correct number of variables 'n' passed as an argument.
    current_assignment = [random.choice([True, False]) for _ in range(n)]
    current_score = heuristic(formula, current_assignment)
    
    nodes_visited = 1
    steps = 0

    for i in range(MAX_ITER):
        if current_score == 0:
            return current_assignment, current_score, steps, nodes_visited
        
        best_neighbor = None
        best_neighbor_score = current_score
        
        for neighbor in get_neighborhood_1_flip(current_assignment):
            nodes_visited += 1
            score = heuristic(formula, neighbor)
            if score < best_neighbor_score:
                best_neighbor_score = score
                best_neighbor = neighbor
        
        if best_neighbor is None: # Local minimum
            break
            
        current_assignment = best_neighbor
        current_score = best_neighbor_score
        steps += 1
        
    return current_assignment, current_score, steps, nodes_visited

# FIX: Added 'n' as a parameter.
def beam_search(formula, heuristic, beam_width, n):
    # FIX: Use the correct number of variables 'n' to create the initial beam.
    beam = [[random.choice([True, False]) for _ in range(n)] for _ in range(beam_width)]
    
    nodes_visited = beam_width
    steps = 0

    for i in range(MAX_ITER):
        successors = []
        for assignment in beam:
            score = heuristic(formula, assignment)
            if score == 0:
                return assignment, score, steps, nodes_visited
            
            for neighbor in get_neighborhood_1_flip(assignment):
                successors.append(neighbor)
        
        nodes_visited += len(successors)
        
        unique_successors = list(map(list, set(map(tuple, successors))))
        unique_successors.sort(key=lambda assign: heuristic(formula, assign))
        
        beam = unique_successors[:beam_width]
        steps += 1

    best_assignment = min(beam, key=lambda assign: heuristic(formula, assign)) if beam else []
    best_score = heuristic(formula, best_assignment) if best_assignment else float('inf')
    return best_assignment, best_score, steps, nodes_visited

# FIX: Added 'n' as a parameter.
def variable_neighborhood_descent(formula, heuristic, n):
    neighborhoods = [
        get_neighborhood_1_flip,
        get_neighborhood_adjacent_flip, 
        get_neighborhood_2_flip
    ]
    
    # FIX: Use the correct number of variables 'n'.
    current_assignment = [random.choice([True, False]) for _ in range(n)]
    current_score = heuristic(formula, current_assignment)

    nodes_visited = 1
    steps = 0
    
    i = 0
    while i < MAX_ITER:
        if current_score == 0:
            return current_assignment, current_score, steps, nodes_visited

        k = 0
        moved = False
        while k < len(neighborhoods):
            best_neighbor_in_Nk = None
            best_score_in_Nk = current_score
            
            for neighbor in neighborhoods[k](current_assignment):
                nodes_visited += 1
                score = heuristic(formula, neighbor)
                if score < best_score_in_Nk:
                    best_score_in_Nk = score
                    best_neighbor_in_Nk = neighbor
            
            if best_neighbor_in_Nk is not None:
                current_assignment = best_neighbor_in_Nk
                current_score = best_score_in_Nk
                steps += 1
                moved = True
                k = 0  # Go back to the first neighborhood
            else:
                k += 1 # Try the next neighborhood
        
        if not moved: # If no neighborhood provided an improvement, stop.
            break
        i += 1

    return current_assignment, current_score, steps, nodes_visited

# ==============================================================================
# 5. EXPERIMENT RUNNER
# ==============================================================================
def run_experiment():
    problem_configs = [
        (20, 70),  # m/n = 3.5 (Easier)
        (20, 85),  # m/n = 4.25 (Hard)
        (20, 100)  # m/n = 5.0 (Easier, more solutions)
    ]

    # FIX: Update lambdas to accept and pass 'n'.
    algorithms = {
        "Hill-Climbing": hill_climbing,
        "Beam Search (w=3)": lambda f, h, n_vars: beam_search(f, h, 3, n_vars),
        "Beam Search (w=4)": lambda f, h, n_vars: beam_search(f, h, 4, n_vars),
        "VND": variable_neighborhood_descent,
    }

    heuristics = {
        "h1_unsatisfied": h1_unsatisfied_clauses,
        "h2_weighted": h2_unsatisfied_weighted,
    }
    
    print(f"{'='*100}")
    print(f"{'Running 3-SAT Performance Comparison':^100}")
    print(f"{'='*100}")

    for n, m in problem_configs:
        print(f"\n--- Problem: n={n}, m={m} (ratio={m/n:.2f}) ---")
        formula = generate_3sat_problem(n, m)
        if formula is None or not all(len(c) == 3 for c in formula):
            print("Skipping malformed problem.")
            continue
        
        print(f"{'Algorithm':<20} | {'Heuristic':<15} | {'Solved?':<7} | {'Score':<7} | {'Time (s)':<10} | {'Steps':<7} | {'Nodes':<8} | {'Penetrance':<10}")
        print(f"-"*100)

        for alg_name, alg_func in algorithms.items():
            for h_name, h_func in heuristics.items():
                start_time = time.time()
                # FIX: Pass the correct 'n' to the algorithm function.
                assignment, score, steps, nodes = alg_func(formula, h_func, n)
                end_time = time.time()
                
                duration = end_time - start_time
                solved = "Yes" if score == 0 else "No"
                penetrance = (steps / nodes) if nodes > 0 else 0
                
                print(f"{alg_name:<20} | {h_name:<15} | {solved:<7} | {score:<7.2f} | {duration:<10.4f} | {steps:<7} | {nodes:<8} | {penetrance:<10.4f}")

if __name__ == "__main__":
    run_experiment()

