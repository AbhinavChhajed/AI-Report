import heapq
import re
import time

# ==============================================================================
#  Helper Functions
# ==============================================================================

def simple_tokenizer(text):
    """
    A basic sentence tokenizer that splits text by ., ?, ! and cleans it.
    This is used because the problem specified not to use NLTK.
    """
    # Normalize text: lowercase and remove non-alphanumeric/space/punctuation
    text = text.lower()
    text = re.sub(r'[^a-z0-9\s.?!]', '', text)
    
    # Split by sentence-ending punctuation
    sentences = re.split(r'(?<=[.?!])\s*', text)
    
    # Filter out any empty strings that may result from splitting
    return [s.strip() for s in sentences if s.strip()]

def levenshtein_distance(s1, s2):
    """
    Calculates the Levenshtein distance between two strings.
    This is the cost of an 'align' move.
    """
    if len(s1) < len(s2):
        return levenshtein_distance(s2, s1)

    if len(s2) == 0:
        return len(s1)

    previous_row = range(len(s2) + 1)
    for i, c1 in enumerate(s1):
        current_row = [i + 1]
        for j, c2 in enumerate(s2):
            insertions = previous_row[j + 1] + 1
            deletions = current_row[j] + 1
            substitutions = previous_row[j] + (c1 != c2)
            current_row.append(min(insertions, deletions, substitutions))
        previous_row = current_row
    
    return previous_row[-1]

# ==============================================================================
# A* Implementation Components (in the style of the 8-Puzzle Solver)
# ==============================================================================

class Node:
    """
    A node in the search graph. In this problem, a node represents a
    state in the alignment grid.
    """
    def __init__(self, state, parent=None, g=0, h=0, move=None):
        self.state = state  # A tuple (i, j) for sentence indices
        self.parent = parent
        self.g = g  # Cost from start to current node
        self.h = h  # Heuristic: estimated cost from current to goal
        self.f = g + h  # Total estimated cost
        self.move = move # The move that led to this state: 'align', 'skip_doc1', 'skip_doc2'

    def __lt__(self, other):
        """
        Comparison for the priority queue. A* prioritizes nodes with the lowest f-cost.
        If f-costs are equal, it can act as a tie-breaker (e.g., using g-cost).
        """
        if self.f == other.f:
            return self.g < other.g
        return self.f < other.f

def heuristic(current_state, goal_state, avg_skip_penalty):
    """
    The heuristic function h(n). It estimates the cost to get from the
    current state to the goal. This must be an admissible heuristic.
    """
    i, j = current_state
    goal_i, goal_j = goal_state
    
    # Gap-Based Heuristic: The minimum cost is the number of remaining sentences
    # that *must* be skipped, multiplied by an average skip penalty.
    rem_sents_doc1 = goal_i - i
    rem_sents_doc2 = goal_j - j
    
    # The minimum number of skips is the difference in the number of remaining sentences.
    min_skips = abs(rem_sents_doc1 - rem_sents_doc2)
    
    return min_skips * avg_skip_penalty

def get_successors(node, doc1_sents, doc2_sents, goal_state, avg_skip_penalty):
    """
    Generates the next possible nodes (states) from the current node.
    These are the three possible moves: align, skip doc1, or skip doc2.
    """
    successors = []
    i, j = node.state
    
    # Successor 1: Align sentence i with sentence j
    if i < len(doc1_sents) and j < len(doc2_sents):
        new_state = (i + 1, j + 1)
        align_cost = levenshtein_distance(doc1_sents[i], doc2_sents[j])
        g_cost = node.g + align_cost
        h_cost = heuristic(new_state, goal_state, avg_skip_penalty)
        successors.append(Node(new_state, node, g_cost, h_cost, move=('align', i, j)))

    # Successor 2: Skip sentence i in Document 1
    if i < len(doc1_sents):
        new_state = (i + 1, j)
        skip_cost = len(doc1_sents[i])  # Penalty is the length of the sentence
        g_cost = node.g + skip_cost
        h_cost = heuristic(new_state, goal_state, avg_skip_penalty)
        successors.append(Node(new_state, node, g_cost, h_cost, move=('skip_doc1', i)))

    # Successor 3: Skip sentence j in Document 2
    if j < len(doc2_sents):
        new_state = (i, j + 1)
        skip_cost = len(doc2_sents[j])  # Penalty is the length of the sentence
        g_cost = node.g + skip_cost
        h_cost = heuristic(new_state, goal_state, avg_skip_penalty)
        successors.append(Node(new_state, node, g_cost, h_cost, move=('skip_doc2', j)))
        
    return successors

def search_agent(doc1_sents, doc2_sents):
    """
    The main A* search algorithm. It finds the optimal alignment path.
    """
    start_state = (0, 0)
    goal_state = (len(doc1_sents), len(doc2_sents))
    
    if not doc1_sents and not doc2_sents:
        return []

    # Calculate average sentence length for the heuristic's skip penalty
    all_sents = doc1_sents + doc2_sents
    avg_skip_penalty = sum(len(s) for s in all_sents) / len(all_sents) if all_sents else 0

    start_node = Node(start_state, g=0, h=heuristic(start_state, goal_state, avg_skip_penalty))
    
    frontier = [start_node]  # Priority queue (min-heap)
    visited = set() # Using a set to store visited states for efficiency
    
    nodes_explored = 0
    
    while frontier:
        # Pop the node with the lowest f-cost from the priority queue
        node = heapq.heappop(frontier)

        if node.state in visited:
            continue
        visited.add(node.state)
        nodes_explored += 1

        # Check if the goal state is reached
        if node.state == goal_state:
            path = []
            while node.parent: # Trace back from goal to start
                path.append(node.move)
                node = node.parent
            print(f"\nOptimal alignment found! Explored {nodes_explored} states.")
            return path[::-1] # Return reversed path

        # Get successors and add them to the frontier
        for successor in get_successors(node, doc1_sents, doc2_sents, goal_state, avg_skip_penalty):
            if successor.state not in visited:
                heapq.heappush(frontier, successor)
    
    print(f"No solution found after exploring {nodes_explored} states.")
    return None

def analyze_path_for_plagiarism(path, doc1_sents, doc2_sents, similarity_threshold=0.8):
    """
    Processes the final alignment path to identify and report plagiarism.
    """
    print("\n--- Plagiarism Analysis ---")
    if not path:
        print("The alignment path is empty. No analysis to perform.")
        return

    print(f"Identifying aligned sentences with similarity >= {similarity_threshold*100}%...\n")
    plagiarized_count = 0
    for move in path:
        if move and move[0] == 'align':
            _, i, j = move
            s1 = doc1_sents[i]
            s2 = doc2_sents[j]
            dist = levenshtein_distance(s1, s2)
            max_len = max(len(s1), len(s2))
            
            # Avoid division by zero for empty sentences
            if max_len == 0:
                similarity = 1.0 if dist == 0 else 0.0
            else:
                similarity = 1 - (dist / max_len)

            if similarity >= similarity_threshold:
                plagiarized_count += 1
                print(f"Potential Plagiarism Detected (Similarity: {similarity:.2%}):")
                print(f"  Doc 1, Sent {i+1}: '{s1}'")
                print(f"  Doc 2, Sent {j+1}: '{s2}'")
                print("-" * 20)
    
    if plagiarized_count == 0:
        print("No sentence pairs met the plagiarism threshold.")

# ==============================================================================
# Main Execution
# ==============================================================================
if __name__ == "__main__":
    
    # --- Test Case 1: Partial Overlap (Should find plagiarism) ---
    doc1 = "The quick brown fox jumps over the lazy dog. A journey of a thousand miles begins with a single step. To be or not to be, that is the question."
    doc2 = "A journey of a thousand miles begins with a single step. The quick brown fox leaped over the lazy dog. This is an extra sentence."

    print("="*50)
    print("Running Test Case: Partial Overlap")
    print("="*50)

    # 1. Preprocess and Tokenize Text
    doc1_sentences = simple_tokenizer(doc1)
    doc2_sentences = simple_tokenizer(doc2)
    
    print("Doc 1 Sentences:", doc1_sentences)
    print("Doc 2 Sentences:", doc2_sentences)

    # 2. Run the A* Search Agent to find the best alignment
    start_time = time.time()
    solution_path = search_agent(doc1_sentences, doc2_sentences)
    end_time = time.time()
    
    print(f"Search completed in {end_time - start_time:.4f} seconds.")

    # 3. Analyze the result for plagiarism
    if solution_path:
        analyze_path_for_plagiarism(solution_path, doc1_sentences, doc2_sentences, similarity_threshold=0.7)
    else:
        print("Could not find an alignment path.")
        
    # --- Test Case 2: Completely Different Documents ---
    doc3 = "Artificial intelligence is a field of computer science. It focuses on creating intelligent machines."
    doc4 = "The sky is blue on a clear day. Photosynthesis is the process used by plants to convert light energy into chemical energy."

    print("\n" + "="*50)
    print("Running Test Case: Different Documents")
    print("="*50)

    doc3_sentences = simple_tokenizer(doc3)
    doc4_sentences = simple_tokenizer(doc4)
    
    solution_path_2 = search_agent(doc3_sentences, doc4_sentences)
    if solution_path_2:
        analyze_path_for_plagiarism(solution_path_2, doc3_sentences, doc4_sentences)