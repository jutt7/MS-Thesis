from __future__ import annotations
from typing import List, Tuple, Any, Dict, Optional
import importlib.util, os

Clause = List[int]

def build_wedding_problem() -> Tuple[int, List[Clause], List[int], int]:
    # The Wedding Problem Data
    # 3 variables: 1=Bride, 2=Groom, 3=BestMan
    num_vars = 3
    top_weight = 10
    
    data = [
        ([1, 2],   10),
        ([-1, -2], 10),
        ([-1],      1),
        ([-2, 3],   5)
    ]
    
    clauses = [item[0] for item in data]
    weights = [item[1] for item in data]
    
    return num_vars, clauses, weights, top_weight

def clause_satisfied(clause: Clause, a: List[Optional[int]]) -> bool:
    for lit in clause:
        v = abs(lit)
        if not (0 <= v < len(a)):
            return False
        val = a[v]
        if lit > 0 and val == 1:
            return True
        if lit < 0 and val == 0:
            return True
    return False

def calculate_maxsat_score(clauses: List[Clause], weights: List[int], top_weight: int, assign: List[Optional[int]]) -> Tuple[float, str]:
    hard_violation = False
    current_soft_score = 0
    total_soft_score = 0
    
    # 1. Calculate scores
    for i, clause in enumerate(clauses):
        w = weights[i]
        is_sat = clause_satisfied(clause, assign)
        
        if w == top_weight:
            # Hard Constraint
            if not is_sat:
                hard_violation = True
        else:
            # Soft Constraint
            total_soft_score += w
            if is_sat:
                current_soft_score += w
                
    # 2. Determine Final Fitness
    # If ANY hard constraint is broken, fitness is 0
    if hard_violation:
        return 0.0, f"BROKEN_HARD_CONSTRAINT"
    
    # Otherwise, fitness is percentage of soft constraints satisfied
    if total_soft_score == 0:
        return 1.0, "SAT_NO_SOFT"
        
    fitness = current_soft_score / total_soft_score
    return fitness, f"Soft Score: {current_soft_score}/{total_soft_score}"

def _import_candidate(path: str):
    abs_path = os.path.abspath(path)
    spec = importlib.util.spec_from_file_location("candidate_prog", abs_path)
    if spec is None or spec.loader is None:
        raise ImportError(f"Cannot load module from path: {abs_path}")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod) 
    return mod

def _normalize(assign: List[Optional[int]], n: int) -> List[Optional[int]]:
    if not isinstance(assign, list):
        return [None] * (n + 1)
    
    # Ensure correct length
    if len(assign) < n + 1:
        assign = assign + [0] * ((n + 1) - len(assign))
    
    out: List[Optional[int]] = [None]
    for i in range(1, n + 1):
        try:
            val = assign[i]
            out.append(1 if val else 0)
        except IndexError:
            out.append(0)
    return out

def evaluate(candidate_module_path: str) -> Dict[str, object]:
    n, clauses, weights, top_weight = build_wedding_problem()
    
    try:
        cand = _import_candidate(candidate_module_path)
       
        if not hasattr(cand, "run_search"):
            raise AttributeError("No callable run_search().")
            
        assign = cand.run_search(num_vars=n, clauses=clauses, weights=weights, top_weight=top_weight)
        assign = _normalize(assign, n)
        
    except Exception as e:
        return {"combined_score": 0.0, "success": False, "message": str(e), "solution": "0"*n}

    fitness, msg = calculate_maxsat_score(clauses, weights, top_weight, assign)
    
    bits = ''.join(str(x) for x in assign[1:])
    
    return {
        "combined_score": fitness,
        "success": fitness == 1.0,
        "message": f"{msg} | sol={bits}",
        "solution": bits,
    }