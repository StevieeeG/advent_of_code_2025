import argparse
import sys
from typing import List, Counter as CounterType
from collections import Counter

def parse_input(file_path: str) -> List[str]:
    """Reads lines from the input file."""
    try:
        with open(file_path, 'r') as f:
            lines = [line.rstrip('\n') for line in f]
        return lines
    except FileNotFoundError:
        print(f"Error: {file_path} not found")
        sys.exit(1)

def solve(file_path: str) -> int:
    lines = parse_input(file_path)
    if not lines:
        return 0

    max_len = max(len(line) for line in lines)
    # Pad to make grid access safe/easy
    grid = [line.ljust(max_len, '.') for line in lines]
    
    # Find start
    start_col = -1
    for c, char in enumerate(grid[0]):
        if char == 'S':
            start_col = c
            break
            
    if start_col == -1:
        return 0
        
    active_cols: CounterType[int] = Counter()
    active_cols[start_col] = 1
    
    total_timelines = 0
    
    # Process from row 1 downwards
    for r in range(1, len(grid)):
        next_cols: CounterType[int] = Counter()
        row_str = grid[r]
        
        for col, count in active_cols.items():
            if col < 0 or col >= max_len:
                total_timelines += count
                continue
            
            char = row_str[col]
            
            if char == '^':
                # Split logic
                left = col - 1
                right = col + 1
                
                if left < 0 or left >= max_len:
                    total_timelines += count
                else:
                    next_cols[left] += count
                    
                if right < 0 or right >= max_len:
                    total_timelines += count
                else:
                    next_cols[right] += count

            else:
                # Pass through
                next_cols[col] += count
                
        active_cols = next_cols
        
        if not active_cols:
            break
            
    total_timelines += sum(active_cols.values())
    return total_timelines

def main():
    parser = argparse.ArgumentParser(description='AoC 2025 Day 7 Solution')
    parser.add_argument('input_file', nargs='?', default='input.txt', help='Input file path')
    args = parser.parse_args()

    result = solve(args.input_file)
    print(f"Total Splits: {result}")

if __name__ == '__main__':
    main()
