import random
from typing import List, Optional

def run_search(num_vars: int, clauses: List[List[int]], weights: List[int], top_weight: int) -> List[int]:

    def ensure_len(a: List[Optional[int]]) -> List[Optional[int]]:
        target = num_vars + 1
        if len(a) < target:
            a = a + [0] * (target - len(a))
        return a[:target]

    def rand_assign() -> List[Optional[int]]:
        return [None] + [random.randint(0, 1) for _ in range(num_vars)]

    def flip(a: List[Optional[int]], v: int):
        if 1 <= v < len(a):
            a[v] = 1 - a[v] # Simple bit flip 0->1, 1->0

    def clause_satisfied(clause, a: List[Optional[int]]) -> bool:
        for lit in clause:
            v = abs(lit)
            if v >= len(a): continue 
            val = a[v]
            if (lit > 0 and val == 1) or (lit < 0 and val == 0):
                return True
        return False

    def weighted_score(a: List[Optional[int]]) -> int:
        total = 0
        for i, clause in enumerate(clauses):
            if clause_satisfied(clause, a):
                total += weights[i]
        return total

    # Initial Random Guess
    a = ensure_len(rand_assign())
    best_s = weighted_score(a)
    
    # Try flipping every variable once to see if score improves
    
    for _ in range(num_vars * 2): # Iterate a few times
        improved = False
        for i in range(1, num_vars + 1):
            flip(a, i)
            new_s = weighted_score(a)
            
            if new_s > best_s:
                best_s = new_s
                improved = True
            else:
                flip(a, i) # Flip back if no improvement
        
        if not improved:
            break

    return a