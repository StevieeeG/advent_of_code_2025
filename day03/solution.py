import argparse
import sys
from pathlib import Path
from typing import List

def read_input(file_path: Path) -> List[str]:
    """Reads non-empty lines from the input file."""
    if not file_path.exists():
        print(f"Error: {file_path} not found")
        sys.exit(1)
    return [line.strip() for line in file_path.read_text().splitlines() if line.strip()]

def find_max_sequence(line: str, length: int) -> int:
    """
    Finds the maximum number of a given length formed by digits in the line
    preserving their relative order.
    """
    n = len(line)
    if n < length:
        return 0

    current_idx = 0
    digits = []
    
    for k in range(length, 0, -1):
        # Remaining chars must be at least k-1
        end_search = n - k + 1
        
        best_digit = -1
        best_idx = -1
        
        # Greedy choice: pick largest available digit
        for i in range(current_idx, end_search):
            d = int(line[i])
            if d > best_digit:
                best_digit = d
                best_idx = i
            if d == 9: 
                break
        
        if best_idx == -1:
            return 0
            
        digits.append(str(best_digit))
        current_idx = best_idx + 1
        
    return int("".join(digits))

def solve_day3(lines: List[str]) -> None:
    part1_total = sum(find_max_sequence(line, 2) for line in lines)
    print(f"Part 1 Total output joltage: {part1_total}")

    part2_total = sum(find_max_sequence(line, 12) for line in lines)
    print(f"Part 2 Total output joltage: {part2_total}")

def main():
    parser = argparse.ArgumentParser(description='AoC 2025 Day 3 Solution')
    parser.add_argument('input_file', nargs='?', default='input.txt', help='Input file path')
    args = parser.parse_args()

    input_path = Path(args.input_file)
    lines = read_input(input_path)
    if lines:
        solve_day3(lines)

if __name__ == '__main__':
    main()
