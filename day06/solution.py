import argparse
import sys
from typing import List, Dict, Union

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
    # Pad lines to the same length for easier column processing
    padded_lines = [line.ljust(max_len) for line in lines]
    
    # Identify empty columns (separators)
    empty_cols = []
    for col in range(max_len):
        is_empty = True
        for line in padded_lines:
            if line[col] != ' ':
                is_empty = False
                break
        if is_empty:
            empty_cols.append(col)
            
    # Add boundary columns for easier slicing
    boundaries = [-1] + empty_cols + [max_len]
    
    problems: List[Dict[str, Union[str, List[int]]]] = []
    for i in range(len(boundaries) - 1):
        start_col = boundaries[i] + 1
        end_col = boundaries[i+1]
        
        if start_col >= end_col:
            continue
            
        # Extract the slice for this problem
        col_slice = [line[start_col:end_col] for line in padded_lines]
        
        # Check if block has content
        has_content = any(c.strip() for line in col_slice for c in line)
        if not has_content:
            continue

        # Find Operator
        operator = None
        for line in col_slice:
            if '+' in line:
                operator = '+'
                break
            elif '*' in line:
                operator = '*'
                break
        
        if operator is None:
            continue

        # Find Numbers
        # "Cephalopod math is written right-to-left in columns."
        width = end_col - start_col
        numbers = []
        
        # Scan columns Right-to-Left
        for col_idx in range(width - 1, -1, -1):
            digits = []
            for row_line in col_slice:
                char = row_line[col_idx]
                if char.isdigit():
                    digits.append(char)
            
            if digits:
                number_str = "".join(digits)
                numbers.append(int(number_str))
        
        if numbers:
            problems.append({'op': operator, 'nums': numbers})

    total_sum = 0
    for p in problems:
        nums = p['nums']
        op = p['op']
        
        res = 0
        if op == '+':
            res = sum(nums)
        elif op == '*':
            res = 1
            for n in nums:
                res *= n
            
        total_sum += res
        
    return total_sum

def main():
    parser = argparse.ArgumentParser(description='AoC 2025 Day 6 Solution')
    parser.add_argument('input_file', nargs='?', default='input.txt', help='Input file path')
    args = parser.parse_args()

    result = solve(args.input_file)
    print(f"Grand Total: {result}")

if __name__ == '__main__':
    main()
