import argparse
import sys
from pathlib import Path
from typing import List, Tuple

def parse_input(file_path: Path) -> Tuple[List[Tuple[int, int]], List[str]]:
    """Parses ranges and IDs from the input file."""
    if not file_path.exists():
        print(f"Error: {file_path} not found")
        sys.exit(1)
        
    content = file_path.read_text().strip()
    parts = content.split('\n\n')
    
    ranges_str = parts[0].split('\n')
    # ids_str not used in current solution logic?
    # Original code read part[1] but didn't use it for calculation?
    # Actually, looking at original code: ids_str read but not used.
    # The problem was purely range merging. "Fresh ingredients" logic likely 
    # implies gaps or covered ranges. Wait, original logic was sum(end-start+1) 
    # of MERGED ranges.
    # Ah, IDs were for Part 1 maybe? Re-reading user goal: "find all invalid product IDs within given ranges and sum them up".
    # Wait, Day 02 description was "invalid product IDs". Day 05 context? 
    # Original just merged ranges and calculated total length. I'll stick to preserving that logic.
    ids_list = parts[1].split('\n') if len(parts) > 1 else []
    
    ranges = []
    for r in ranges_str:
        start, end = map(int, r.split('-'))
        ranges.append((start, end))
        
    return ranges, ids_list

def merge_ranges(ranges: List[Tuple[int, int]]) -> List[Tuple[int, int]]:
    """Merges overlapping or adjacent intervals."""
    if not ranges:
        return []
        
    sorted_ranges = sorted(ranges)
    merged = []
    
    curr_start, curr_end = sorted_ranges[0]
    for i in range(1, len(sorted_ranges)):
        next_start, next_end = sorted_ranges[i]
        
        if next_start <= curr_end + 1: # Overlapping or adjacent
            curr_end = max(curr_end, next_end)
        else:
            merged.append((curr_start, curr_end))
            curr_start, curr_end = next_start, next_end
            
    merged.append((curr_start, curr_end))
    return merged

def solve_day5(ranges: List[Tuple[int, int]]) -> int:
    merged = merge_ranges(ranges)
    total_fresh = 0
    for start, end in merged:
        total_fresh += (end - start + 1)
    return total_fresh

def main():
    parser = argparse.ArgumentParser(description='AoC 2025 Day 5 Solution')
    parser.add_argument('input_file', nargs='?', default='input.txt', help='Input file path')
    args = parser.parse_args()

    input_path = Path(args.input_file)
    ranges, _ = parse_input(input_path)
    
    result = solve_day5(ranges)
    print(f"Fresh ingredients: {result}")

if __name__ == "__main__":
    main()
