import random
import sys

def generate_k_sat_guaranteed(n, m, k):
    """
    Generates a random k-SAT problem, guaranteeing every variable (1 to n)
    is used at least once.

    This function first ensures all 'n' variables are placed into clauses,
    then fills the remaining required clauses randomly.

    Args:
        n (int): The number of variables (e.g., 10 means variables x1 to x10).
        m (int): The total number of clauses to generate.
        k (int): The number of distinct literals per clause.

    Returns:
        list: A list of lists, where each inner list is a clause.
              Returns None if the parameters make the request impossible.
    """
    # --- Input Validation ---
    if m * k < n:
        print(f"\nError: Impossible to use all {n} variables.")
        print(f"The formula only has {m} clauses * {k} literals/clause = {m*k} total literal slots.")
        return None
    if k > n:
        print(f"\nError: k ({k}) cannot be greater than n ({n}).")
        return None

    formula = []
    all_variables = list(range(1, n + 1))
    
    # --- Phase 1: Guaranteed Inclusion of All Variables ---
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

    # --- Phase 2: Randomly Fill Remaining Clauses ---
    num_remaining_clauses = m - len(formula)
    for _ in range(num_remaining_clauses):
        random_clause_vars = random.sample(all_variables, k)
        clause = [var * random.choice([-1, 1]) for var in random_clause_vars]
        formula.append(clause)

    random.shuffle(formula)
    return formula

def print_formula(formula, n, m, k):
    """Prints the formula in a human-readable format and verifies the result."""
    print("\n" + "="*50)
    print(f"Generated {k}-SAT Problem (All Variables Guaranteed)")
    print(f"Parameters: n={n} (variables), m={m} (clauses), k={k}")
    print("="*50)
    
    if not formula:
        print("[]")
        return
        
    for i, clause in enumerate(formula):
        readable_clause = " V ".join([f"¬x{abs(lit)}" if lit < 0 else f"x{lit}" for lit in clause])
        print(f"  Clause {i+1:>2}: ({readable_clause})")
    
    # --- Verification Step ---
    used_vars = set(abs(lit) for clause in formula for lit in clause)
    print("-" * 50)
    print(f"Verification:")
    print(f"Total unique variables used: {len(used_vars)} out of {n}")
    
    if len(used_vars) == n:
        print("✅ Success! All variables from 1 to n were included.")
    else:
        # FIX: Initialize all_variables here to find the missing ones.
        # The function already knows 'n', so we can easily recreate the set.
        all_variables_set = set(range(1, n + 1))
        missing = all_variables_set - used_vars
        print("⚠️ Warning: Not all variables were included.")
        print(f"Missing variables: {sorted(list(missing))}")
    print("="*50 + "\n")


# --- Main execution block that runs the program ---
if __name__ == "__main__":
    try:
        num_variables = int(input("Enter the number of variables (n): "))
        num_clauses = int(input("Enter the number of clauses (m): "))
        literals_per_clause = int(input("Enter the number of literals per clause (k): "))

        ksat_formula = generate_k_sat_guaranteed(num_variables, num_clauses, literals_per_clause)

        if ksat_formula:
            print_formula(ksat_formula, num_variables, num_clauses, literals_per_clause)

    except ValueError:
        print("\nError: Please enter valid integers for all inputs.", file=sys.stderr)
    except Exception as e:
        print(f"\nAn unexpected error occurred: {e}", file=sys.stderr)