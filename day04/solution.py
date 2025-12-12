import argparse
import sys
from pathlib import Path
from typing import List, Tuple

def parse_grid(file_path: Path) -> List[List[str]]:
    """Reads the grid from the input file."""
    if not file_path.exists():
        print(f"Error: {file_path} not found")
        sys.exit(1)
    return [[*line.strip()] for line in file_path.read_text().splitlines()]

def _count_neighbors(grid: List[List[str]], r: int, c: int, rows: int, cols: int) -> int:
    """Counts adjacent '@' rolls."""
    count = 0
    for dr in [-1, 0, 1]:
        for dc in [-1, 0, 1]:
            if dr == 0 and dc == 0:
                continue
            nr, nc = r + dr, c + dc
            if 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] == '@':
                count += 1
    return count

def _find_removable_rolls(grid: List[List[str]], rows: int, cols: int) -> List[Tuple[int, int]]:
    """Identifies rolls to be removed in the current iteration."""
    to_remove = []
    for r in range(rows):
        for c in range(cols):
            if grid[r][c] == '@':
                if _count_neighbors(grid, r, c, rows, cols) < 4:
                    to_remove.append((r, c))
    return to_remove

def count_accessible_rolls(grid: List[List[str]]) -> int:
    """
    Iteratively removes paper rolls ('@') that have fewer than 4 neighbors.
    Returns the total number of removed rolls.
    """
    rows = len(grid)
    cols = len(grid[0]) if rows > 0 else 0
    total_removed = 0
    
    # 1. Initial full scan to find first batch of removals
    to_remove = set()
    for r in range(rows):
        for c in range(cols):
            if grid[r][c] == '@':
                if _count_neighbors(grid, r, c, rows, cols) < 4:
                    to_remove.add((r, c))
    
    # 2. Iterative processing of ONLY neighbors of removed cells
    while to_remove:
        total_removed += len(to_remove)
        
        # Remove current batch
        for r, c in to_remove:
            grid[r][c] = '.'
            
        next_remove = set()
        candidates_to_check = set()
        
        # Identify neighbors of removed cells that might now be unstable
        for r, c in to_remove:
            for dr in [-1, 0, 1]:
                for dc in [-1, 0, 1]:
                    if dr == 0 and dc == 0: continue
                    nr, nc = r + dr, c + dc
                    if 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] == '@':
                        candidates_to_check.add((nr, nc))
        
        # Check only those candidates
        for r, c in candidates_to_check:
            if _count_neighbors(grid, r, c, rows, cols) < 4:
                next_remove.add((r, c))
                
        to_remove = next_remove
            
    return total_removed

def solve(input_path: Path) -> int:
    grid = parse_grid(input_path)
    if not grid:
        return 0
    return count_accessible_rolls(grid)

def main():
    parser = argparse.ArgumentParser(description='AoC 2025 Day 4 Solution')
    parser.add_argument('input_file', nargs='?', default='input.txt', help='Input file path')
    args = parser.parse_args()

    input_path = Path(args.input_file)
    result = solve(input_path)
    print(f"Accessible rolls: {result}")

if __name__ == "__main__":
    main()
