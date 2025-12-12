import argparse
import sys
from pathlib import Path
from typing import List, Tuple

def read_input(file_path: Path) -> List[str]:
    """Reads non-empty lines from the input file."""
    if not file_path.exists():
        print(f"Error: {file_path} not found")
        sys.exit(1)
    return [line.strip() for line in file_path.read_text().splitlines() if line.strip()]

def count_multiples(lower: int, upper: int, step: int = 100) -> int:
    """
    Counts multiples of `step` in the interval (lower, upper].
    Formula: floor(upper / step) - floor(lower / step)
    """
    return upper // step - lower // step

def solve_day1(lines: List[str]) -> Tuple[int, int]:
    """
    Solves Day 1 Part 1 and Part 2.
    
    Args:
        lines: List of input instruction strings (e.g., "R50").
        
    Returns:
        Tuple containing (Part 1 Password, Part 2 Password).
    """
    dial_pos = 50
    part1_zeros = 0
    part2_zeros = 0

    for line in lines:
        if not line:
            continue
        direction = line[0]
        try:
            distance = int(line[1:])
        except ValueError:
            continue

        if direction == 'L':
            # Range [dial_pos - distance, dial_pos)
            # Equivalent to counting multiples in (dial_pos - distance - 1, dial_pos - 1]
            start_val = dial_pos - distance - 1
            end_val = dial_pos - 1
            
            part2_zeros += count_multiples(start_val, end_val)
            dial_pos = (dial_pos - distance) % 100

        elif direction == 'R':
            # Range (dial_pos, dial_pos + distance]
            start_val = dial_pos
            end_val = dial_pos + distance
            
            part2_zeros += count_multiples(start_val, end_val)
            dial_pos = (dial_pos + distance) % 100

        if dial_pos == 0:
            part1_zeros += 1

    return part1_zeros, part2_zeros

def main():
    parser = argparse.ArgumentParser(description='AoC 2025 Day 1 Solution')
    parser.add_argument('input_file', nargs='?', default='input.txt', help='Input file path')
    args = parser.parse_args()
    
    input_path = Path(args.input_file)
    lines = read_input(input_path)
    
    p1, p2 = solve_day1(lines)
    print(f"Part 1 Password: {p1}")
    print(f"Part 2 Password: {p2}")

if __name__ == "__main__":
    main()
