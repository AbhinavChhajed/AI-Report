from collections import deque

def print_path(path):
    """
    Prints the solution path using 'E', 'W', and '_' characters.
    """
    print("🎉 Puzzle Solved! Here is the shortest path:")
    if not path:
        print("No path found.")
        return
        
    for i, state in enumerate(path):
        # The state is already a tuple of characters, so we can join it directly
        display_state = ' '.join(state)
        print(f"Step {i:02d}: {display_state}")

def get_next_states(state):
    """
    Generates all valid next states from the current state based on the puzzle rules.
    """
    next_states = []
    stones = list(state)
    n = len(stones)
    empty_idx = stones.index('_')

    # --- Custom Rule Check ---
    # Checks if the empty stone is between two 'W' and two 'E' rabbits.
    # Pattern: [..., 'W', 'W', '_', 'E', 'E', ...]
    custom_rule_active = False
    if empty_idx > 1 and empty_idx < n - 2:
        if stones[empty_idx - 2] == 'W' and stones[empty_idx - 1] == 'W' and \
           stones[empty_idx + 1] == 'E' and stones[empty_idx + 2] == 'E':
            custom_rule_active = True
            # Find extreme rabbits if the rule is active
            extreme_west_idx = state.index('W') # Finds the first (leftmost) 'W'
            extreme_east_idx = n - 1 - state[::-1].index('E') # Finds the last (rightmost) 'E'

    # Generate moves for each rabbit
    for i in range(n):
        # East-bound rabbits ('E') can only move right -->
        if stones[i] == 'E':
            # Slide: Move one step right to an empty stone
            if i + 1 == empty_idx:
                new_stones = list(stones)
                new_stones[i], new_stones[empty_idx] = new_stones[empty_idx], new_stones[i]
                next_states.append(tuple(new_stones))

            # Jump: Jump over one rabbit to an empty stone
            if i + 2 == empty_idx:
                if custom_rule_active and i != extreme_east_idx:
                    continue 
                new_stones = list(stones)
                new_stones[i], new_stones[empty_idx] = new_stones[empty_idx], new_stones[i]
                next_states.append(tuple(new_stones))

        # West-bound rabbits ('W') can only move left <--
        if stones[i] == 'W':
            # Slide: Move one step left to an empty stone
            if i - 1 == empty_idx:
                new_stones = list(stones)
                new_stones[i], new_stones[empty_idx] = new_stones[empty_idx], new_stones[i]
                next_states.append(tuple(new_stones))

            # Jump: Jump over one rabbit to an empty stone
            if i - 2 == empty_idx:
                if custom_rule_active and i != extreme_west_idx:
                    continue
                new_stones = list(stones)
                new_stones[i], new_stones[empty_idx] = new_stones[empty_idx], new_stones[i]
                next_states.append(tuple(new_stones))
                
    return next_states

def solve_rabbit_puzzle():
    """
    Solves the rabbit leap puzzle using Breadth-First Search (BFS).
    """
    start_state = ('E', 'E', 'E', '_', 'W', 'W', 'W')
    goal_state = ('W', 'W', 'W', '_', 'E', 'E', 'E')

    queue = deque([(start_state, [start_state])])
    visited = {start_state}

    while queue:
        current_state, path = queue.popleft()

        if current_state == goal_state:
            return path

        for next_state in get_next_states(current_state):
            if next_state not in visited:
                visited.add(next_state)
                new_path = path + [next_state]
                queue.append((next_state, new_path))
    
    return None

# --- Main execution ---
if __name__ == "__main__":
    solution_path = solve_rabbit_puzzle()
    if solution_path:
        print_path(solution_path)
    else:
        print("🤔 Could not find a solution for the puzzle.")