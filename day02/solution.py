import argparse
import sys
from pathlib import Path
from typing import Generator, List, Tuple

def generate_repetitive_numbers(max_val: int) -> List[int]:
    """Generates all repetitive numbers up to max_val using integer arithmetic."""
    results = []
    # Estimated max length: max_val is roughly 10^10, so len ~10.
    # We iterate base length k.
    # Pattern p has length k. 10^(k-1) <= p < 10^k
    
    # Calculate max possible digits from max_val
    if max_val == 0: return []
    s_max = str(max_val) # Still need len, but only once
    max_len = len(s_max)
    
    # Max k is max_len // 2 because we need at least 2 repetitions
    for k in range(1, max_len // 2 + 1):
        start_p = 10**(k-1)
        end_p = 10**k
        
        # Precompute multiplier shift
        shift = 10**k
        
        for p in range(start_p, end_p):
            # Start with 2 repetitions: p * shift + p
            num = p * shift + p
            
            # While num fits in max possible digits (optimization check before value check)
            # Actually just check value > max_val
            while num <= max_val:
                results.append(num)
                
                # Check if adding another repetition exceeds limits
                # Next num would be num * shift + p
                # Check for overflow/length limit loosely
                if num > max_val: # Should be caught by while, but for next iter
                    break
                    
                # To append another p: num = num * 10^k + p
                # Check if this will obviously exceed max_val (by length)
                # If current num is close to max_len digits, next will be too big
                # Logic: if num has N digits, next has N+k. 
                # If N >= max_len, then N+k > max_len -> > max_val (mostly)
                # Just simple math check
                
                if num > max_val // shift: # Next mult will exceed
                     break
                     
                num = num * shift + p
                
    return results

def parse_ranges(content: str) -> List[Tuple[int, int]]:
    """Parses and returns a sorted list of merged ranges."""
    raw_ranges = []
    for part in content.replace('\n', '').split(','):
        if not part: continue
        try:
            start, end = map(int, part.split('-'))
            raw_ranges.append((start, end))
        except ValueError:
            continue
            
    if not raw_ranges:
        return []
        
    # Sort and merge ranges
    raw_ranges.sort()
    merged = []
    if raw_ranges:
        curr_start, curr_end = raw_ranges[0]
        for start, end in raw_ranges[1:]:
            if start <= curr_end + 1: # Merge overlapping or adjacent
                curr_end = max(curr_end, end)
            else:
                merged.append((curr_start, curr_end))
                curr_start, curr_end = start, end
        merged.append((curr_start, curr_end))
        
    return merged

def solve_day2(content: str) -> int:
    """Calculates the sum of all invalid IDs using optimized approach."""
    ranges = parse_ranges(content)
    if not ranges:
        return 0
        
    global_max = ranges[-1][1]
    candidates = generate_repetitive_numbers(global_max)
    
    # Filter using sorted ranges - simple linear scan merge or bisect
    # Since ranges are disjoint and sorted:
    total_sum = 0
    
    # Optimization: iterate candidates and use bisect, OR just iterate ranges if candidates are sorted?
    # candidates are "semi-sorted" (by blocks of k). Let's sort them fully for clean logic?
    # No, iterating ranges is faster if ranges are few. Ranges are few (~30).
    # 100k candidates * 30 ranges is fine.
    
    # Or pre-filter candidates
    for num in candidates:
        # Check against ranges
        # Linear scan of small ranges list is fast enough (30 items)
        for start, end in ranges:
            if start <= num <= end:
                total_sum += num
                break # Disjoint ranges, can break early
            elif num < start:
                # Ranges are sorted. If num < start, it won't match any subsequent range?
                # ONLY if we iterate ranges in order. 
                # If num < range[0].start, it is too small for *this* range. 
                # It might match a later range? No, later ranges have larger start.
                # So if num < start, num is in a gap before this range.
                # Since ranges are sorted ascending: [10-20], [50-60]
                # If num is 5, 5 < 10. Stop checking logic?
                # Yes, if num < start, it can't match this or any future range.
                pass 
                # Wait, loops logic:
                # for start, end in ranges:
                #    if num < start: return False (no match possible)
                #    if num <= end: return True (match!)
                
                # Let's verify logic:
                # R1=[10,20], R2=[30,40]. Num=15.
                # R1: 10<=15<=20 True.
                # Num=25.
                # R1: 25 not in 10-20. 25 < 10 False.
                # R2: 25 < 30 True! Break? Yes, 25 can't be in R2 or R3 (>30).
                break
                
    return total_sum

def main():
    parser = argparse.ArgumentParser(description='AoC 2025 Day 2 Solution')
    parser.add_argument('input_file', nargs='?', default='input.txt', help='Input file path')
    args = parser.parse_args()

    input_path = Path(args.input_file)
    if not input_path.exists():
        print(f"Error: {input_path} not found")
        sys.exit(1)

    result = solve_day2(input_path.read_text().strip())
    print(f"Sum of invalid IDs: {result}")

if __name__ == "__main__":
    main()
