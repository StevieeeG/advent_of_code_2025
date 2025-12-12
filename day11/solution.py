import sys
import argparse
from typing import Dict, List
from collections import defaultdict

def parse_input(filename: str) -> Dict[str, List[str]]:
    graph = defaultdict(list)
    try:
        with open(filename, 'r') as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                parts = line.split(':')
                node = parts[0].strip()
                outputs = parts[1].strip().split()
                graph[node] = outputs
    except FileNotFoundError:
        print(f"Error: File {filename} not found.")
        sys.exit(1)
    return graph

def count_paths(current_node: str, target_node: str, graph: Dict[str, List[str]], memo: Dict[str, int]) -> int:
    if current_node == target_node:
        return 1
    
    if current_node in memo:
        return memo[current_node]
    
    total_paths = 0
    if current_node in graph:
        for neighbor in graph[current_node]:
            total_paths += count_paths(neighbor, target_node, graph, memo)
    
    memo[current_node] = total_paths
    return total_paths

def main():
    parser = argparse.ArgumentParser(description='AoC 2025 Day 11 Solution')
    parser.add_argument('input_file', nargs='?', default='input.txt', help='Input file path')
    args = parser.parse_args()

    graph = parse_input(args.input_file)
    
    start_node = 'you'
    target_node = 'out'
    
    # Part 1
    if start_node in graph:
        memo = {}
        paths = count_paths(start_node, target_node, graph, memo)
        print(f"Part 1: {paths}")

    # Part 2
    # Find paths from 'svr' to 'out' that visit both 'dac' and 'fft'.
    
    # Path 1: svr -> dac -> fft -> out
    p1_segment1 = count_paths('svr', 'dac', graph, {})
    p1_segment2 = count_paths('dac', 'fft', graph, {})
    p1_segment3 = count_paths('fft', 'out', graph, {})
    path1_total = p1_segment1 * p1_segment2 * p1_segment3

    # Path 2: svr -> fft -> dac -> out
    p2_segment1 = count_paths('svr', 'fft', graph, {})
    p2_segment2 = count_paths('fft', 'dac', graph, {})
    p2_segment3 = count_paths('dac', 'out', graph, {})
    path2_total = p2_segment1 * p2_segment2 * p2_segment3
    
    total_part2 = path1_total + path2_total
    print(f"Part 2: {total_part2}")

if __name__ == "__main__":
    main()
