import sys
import os
import re
import argparse

import math
from typing import List, Dict, Tuple, Optional, Any, Union

Machine = Dict[str, Any]

def _parse_machine_entry(line: str) -> Optional[Machine]:
    """Parses a single line of input into a Machine dict."""
    diagram_match = re.search(r'\[([.#]+)\]', line)
    if not diagram_match: return None
    initial_str = diagram_match.group(1)
    target_p1 = [1 if c == '#' else 0 for c in initial_str]
    num_lights = len(target_p1)
    
    buttons_matches = re.findall(r'\(([\d,]+)\)', line)
    
    joltage_match = re.search(r'\{([\d,]+)\}', line)
    if not joltage_match: return None
    target_p2 = [int(x) for x in joltage_match.group(1).split(',')]
    num_counters = len(target_p2)
    
    btn_indices = []
    for btn_str in buttons_matches:
        indices = [int(x) for x in btn_str.split(',')]
        btn_indices.append(indices)
        
    return {
        'p1_target': target_p1,
        'p2_target': target_p2,
        'buttons': btn_indices,
        'num_lights': num_lights,
        'num_counters': num_counters
    }

def parse_input(filename: str) -> List[Machine]:
    """Parses the input file into a list of Machine configurations."""
    machines = []
    try:
        with open(filename, 'r') as f:
            for line in f:
                if not line.strip():
                    continue
                machine = _parse_machine_entry(line)
                if machine:
                    machines.append(machine)
    except FileNotFoundError:
        print(f"Error: {filename} not found")
        sys.exit(1)
    return machines

def _find_pivot_gf2(matrix: List[List[int]], col: int, start_row: int, num_rows: int) -> int:
    """Finds the first row with a 1 in the specified column."""
    for r in range(start_row, num_rows):
        if matrix[r][col] == 1:
            return r
    return -1

def _eliminate_col_gf2(matrix: List[List[int]], pivot_row: int, col: int, num_rows: int, num_vars: int):
    """Eliminates 1s in the column for all other rows."""
    for r in range(num_rows):
        if r != pivot_row and matrix[r][col] == 1:
            for c in range(col, num_vars + 1):
                matrix[r][c] ^= matrix[pivot_row][c]

def _extract_solution_and_kernel(matrix: List[List[int]], pivots: List[Tuple[int, int]], num_vars: int) -> Tuple[List[int], List[List[int]]]:
    """Extracts the particular solution and kernel basis from the RREF matrix."""
    particular_sol = [0] * num_vars
    for r, c in pivots:
        particular_sol[c] = matrix[r][num_vars]
        
    is_pivot = [False] * num_vars
    for _, c in pivots:
        is_pivot[c] = True
    free_vars = [c for c in range(num_vars) if not is_pivot[c]]
    
    kernel = []
    for f in free_vars:
        k_vec = [0] * num_vars
        k_vec[f] = 1
        for r, c in pivots:
            if matrix[r][f] == 1:
                 k_vec[c] = 1
        kernel.append(k_vec)
    return particular_sol, kernel

def solve_system_gf2(num_rows: int, btn_indices: List[List[int]], target: List[int]) -> Optional[Tuple[List[int], List[List[int]]]]:
    """
    Solves a linear system over GF(2) using Gaussian elimination.
    Returns: (particular_solution, kernel_basis) or None if inconsistent.
    """
    num_vars = len(btn_indices)
    matrix = []
    for r in range(num_rows):
        row = [0] * num_vars
        for c, indices in enumerate(btn_indices):
            if r in indices:
                row[c] = 1
        row.append(target[r])
        matrix.append(row)
        
    pivot_row = 0
    pivots = []
    
    for col in range(num_vars):
        if pivot_row >= num_rows:
            break
            
        pivot = _find_pivot_gf2(matrix, col, pivot_row, num_rows)
        if pivot == -1:
            continue
            
        matrix[pivot_row], matrix[pivot] = matrix[pivot], matrix[pivot_row]
        _eliminate_col_gf2(matrix, pivot_row, col, num_rows, num_vars)
        
        pivots.append((pivot_row, col))
        pivot_row += 1
        
    for r in range(pivot_row, num_rows):
        if matrix[r][num_vars] == 1:
            return None
            
    return _extract_solution_and_kernel(matrix, pivots, num_vars)

def vector_add_gf2(v1: List[int], v2: List[int]) -> List[int]:
    return [x ^ y for x, y in zip(v1, v2)]

def _find_min_weight_gf2_solution(xp: List[int], kern: List[List[int]]) -> int:
    """Finds the solution with minimum weight by checking linear combinations of kernel."""
    k_dim = len(kern)
    min_weight = float('inf')
    # Brute force linear combinations of kernel basis (since dim is small)
    for i in range(1 << k_dim):
        candidate = xp[:]
        for j in range(k_dim):
            if (i >> j) & 1:
                candidate = vector_add_gf2(candidate, kern[j])
        w = sum(candidate)
        if w < min_weight: 
            min_weight = w
    return int(min_weight)

def solve_part1(machines: List[Machine]) -> int:
    total = 0
    for m in machines:
        res = solve_system_gf2(m['num_lights'], m['buttons'], m['p1_target'])
        if res is None: continue
        xp, kern = res
        total += _find_min_weight_gf2_solution(xp, kern)
    return int(total)

def _find_pivot_float(matrix: List[List[float]], col: int, start_row: int, num_rows: int) -> int:
    for r in range(start_row, num_rows):
        if abs(matrix[r][col]) > 1e-9:
            return r
    return -1

def _eliminate_col_float(matrix: List[List[float]], pivot_row: int, col: int, num_rows: int, num_vars: int):
    # Normalize pivot row
    pivot_val = matrix[pivot_row][col]
    for c in range(col, num_vars + 1):
        matrix[pivot_row][c] /= pivot_val
        
    # Eliminate other rows
    for r in range(num_rows):
        if r != pivot_row and abs(matrix[r][col]) > 1e-9:
            factor = matrix[r][col]
            for c in range(col, num_vars + 1):
                matrix[r][c] -= factor * matrix[pivot_row][c]

def rref_float(matrix_in: List[List[int]], vector_b: List[int]) -> Optional[Tuple[List[List[float]], List[Tuple[int, int]], List[int]]]:
    """Computes RREF over Floats. Returns (RREF_Matrix, Pivots, FreeVars)."""
    num_rows = len(matrix_in)
    num_vars = len(matrix_in[0])
    
    # Augmented matrix with Floats
    aug_matrix = []
    for r in range(num_rows):
        row = [float(x) for x in matrix_in[r]] + [float(vector_b[r])]
        aug_matrix.append(row)
        
    pivot_row = 0
    pivots = [] # (row, col)
    
    for col in range(num_vars):
        if pivot_row >= num_rows:
            break
            
        pivot_idx = _find_pivot_float(aug_matrix, col, pivot_row, num_rows)
        if pivot_idx == -1:
            continue
            
        aug_matrix[pivot_row], aug_matrix[pivot_idx] = aug_matrix[pivot_idx], aug_matrix[pivot_row]
        _eliminate_col_float(aug_matrix, pivot_row, col, num_rows, num_vars)
                    
        pivots.append((pivot_row, col))
        pivot_row += 1
        
    # Check consistency
    for r in range(pivot_row, num_rows):
        if abs(aug_matrix[r][num_vars]) > 1e-9:
            return None 
            
    is_pivot = [False] * num_vars
    for _, c in pivots:
        is_pivot[c] = True
    free_vars = [c for c in range(num_vars) if not is_pivot[c]]
    
    return aug_matrix, pivots, free_vars

class ILPSolver:
    """Helper class to solve the Integer Linear Programming problem via backtracking."""
    
    def __init__(self, rref_matrix: List[List[float]], pivots: List[Tuple[int, int]], free_vars: List[int], upper_bounds: List[Union[int, float]]):
        self.matrix = rref_matrix
        self.pivots = pivots
        self.free_vars = free_vars
        self.ub = upper_bounds
        self.num_vars = len(upper_bounds)
        self.num_free = len(free_vars)
        self.num_pivots = len(pivots)
        self.best_cost = float('inf')
        
        # Extract equation constants and coefficients for faster access
        # Pivot variables are expressed as: x_p = Const - sum(Coef * x_free)
        self.eq_consts = [self.matrix[r][self.num_vars] for r, _ in self.pivots]
        self.eq_coefs = [[self.matrix[r][f] for f in self.free_vars] for r, _ in self.pivots]
        
        self.future_min = []
        self.future_max = []
        self.precompute_lookahead()

    def _compute_single_var_lookahead(self, f_idx: int):
        """Computes future limits for a single free variable index."""
        f_var = self.free_vars[f_idx]
        limit = self.ub[f_var]
        for p in range(self.num_pivots):
            coef = self.eq_coefs[p][f_idx]
            term_min = min(coef * 0, coef * limit)
            term_max = max(coef * 0, coef * limit)
            
            self.future_min[p][f_idx] = self.future_min[p][f_idx+1] + term_min
            self.future_max[p][f_idx] = self.future_max[p][f_idx+1] + term_max

    def precompute_lookahead(self):
        """Precomputes min/max potential sums of remaining terms to prune recursion."""
        self.future_min = [[0.0] * (self.num_free + 1) for _ in range(self.num_pivots)]
        self.future_max = [[0.0] * (self.num_free + 1) for _ in range(self.num_pivots)]
        
        for f_idx in range(self.num_free - 1, -1, -1):
            self._compute_single_var_lookahead(f_idx)

    def solve(self) -> int:
        initial_sums = [0.0] * self.num_pivots
        self.backtrack(0, [], initial_sums)
        return int(self.best_cost) if self.best_cost != float('inf') else 0

    def _calculate_dynamic_bounds(self, f_idx: int, current_sums: List[float]) -> Optional[Tuple[int, int]]:
        f_var = self.free_vars[f_idx]
        static_limit = self.ub[f_var]
        
        low = 0.0
        high = float(static_limit)
        
        for p in range(self.num_pivots):
            coef = self.eq_coefs[p][f_idx]
            rhs = self.eq_consts[p] - current_sums[p]
            
            if coef > 1e-9:
                bound = (rhs - self.future_min[p][f_idx+1]) / coef
                if bound < high: high = bound
            elif coef < -1e-9:
                bound = (rhs - self.future_max[p][f_idx+1]) / coef
                if bound > low: low = bound
            else: # coef approx 0
                if self.future_min[p][f_idx+1] > rhs + 1e-9:
                    return None
        
        # Add epsilon for float inaccuracies
        start = math.ceil(low - 1e-9)
        end = math.floor(high + 1e-9)
        
        if start > end:
            return None
            
        return start, end

    def backtrack(self, f_idx: int, current_x_free: List[int], current_sums: List[float]):
        if f_idx == self.num_free:
            self._check_solution(current_x_free, current_sums)
            return

        bounds = self._calculate_dynamic_bounds(f_idx, current_sums)
        if bounds is None:
            return
            
        start, end = bounds
        current_free_cost = sum(current_x_free)
        
        # Try values in range
        for val in range(start, end + 1):
             if current_free_cost + val >= self.best_cost:
                 break
             
             # Incremental update of sums
             new_sums = [s + self.eq_coefs[p][f_idx] * val for p, s in enumerate(current_sums)]
             self.backtrack(f_idx + 1, current_x_free + [val], new_sums)

    def _check_solution(self, current_x_free: List[int], current_sums: List[float]):
        cost = sum(current_x_free)
        pivot_vals = []
        valid = True
        for p in range(self.num_pivots):
            val_float = self.eq_consts[p] - current_sums[p]
            val_int = round(val_float)
            if val_float < -1e-9 or abs(val_float - val_int) > 1e-9:
                valid = False
                break
            pivot_vals.append(val_int)
            cost += val_int
            
        if valid and cost < self.best_cost:
            self.best_cost = cost

def calculate_variable_upper_bounds(matrix_a: List[List[int]], target: List[int], num_rows: int, num_vars: int) -> List[Union[int, float]]:
    """Calculates strict upper bounds for each variable based on single-variable constraints."""
    upper_bounds = [float('inf')] * num_vars
    for c in range(num_vars):
        limit = float('inf')
        constrained = False
        for r in range(num_rows):
            if matrix_a[r][c] == 1:
                constrained = True
                limit = min(limit, target[r])
        if constrained: 
            upper_bounds[c] = limit
        else: 
            # If a variable appears in no equations, it should be 0 to minimize cost
            upper_bounds[c] = 0
    return upper_bounds

from fractions import Fraction # Unused now, but removing breaks earlier code if I missed spots? No I replaced.
# Actually removing the import line.

def solve_system_int_rref(num_rows: int, btn_indices: List[List[int]], target: List[int]) -> int:
    num_vars = len(btn_indices)
    matrix_a = [[0] * num_vars for _ in range(num_rows)]
    for c, indices in enumerate(btn_indices):
        for r in indices:
            if r < num_rows:
                 matrix_a[r][c] = 1
                 
    upper_bounds = calculate_variable_upper_bounds(matrix_a, target, num_rows, num_vars)
        
    res = rref_float(matrix_a, target)
    if res is None:
        return 0 
        
    rref_matrix, pivots, free_vars = res
    
    # Sort free variables by their bounds to prune search space earlier
    free_vars.sort(key=lambda i: upper_bounds[i])
    
    solver = ILPSolver(rref_matrix, pivots, free_vars, upper_bounds)
    return solver.solve()

def solve_part2(machines: List[Machine]) -> int:
    total = 0
    for m in machines:
        res = solve_system_int_rref(m['num_counters'], m['buttons'], m['p2_target'])
        total += res
    return int(total)

def main():
    parser = argparse.ArgumentParser(description='AoC 2025 Day 10 Solution')
    parser.add_argument('input_file', nargs='?', default='input.txt', help='Input file path')
    args = parser.parse_args()

    machines = parse_input(args.input_file)
    p1 = solve_part1(machines)
    print(f"Part 1 Total: {p1}")
    p2 = solve_part2(machines)
    print(f"Part 2 Total: {p2}")

if __name__ == "__main__":
    main()
