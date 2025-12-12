import sys
import os
import argparse
from typing import List, Tuple, Dict

def read_points(input_file: str) -> List[Tuple[int, int, int]]:
    points = []
    try:
        with open(input_file, 'r') as f:
            for line in f:
                if line.strip():
                    points.append(tuple(map(int, line.strip().split(','))))
    except FileNotFoundError:
        print(f"Error: {input_file} not found")
        sys.exit(1)
    return points

class UnionFind:
    def __init__(self, n: int):
        self.parent = [*range(n)]
        self.num_components = n
        
    def find(self, i: int) -> int:
        if self.parent[i] == i:
            return i
        self.parent[i] = self.find(self.parent[i])
        return self.parent[i]
        
    def union(self, i: int, j: int) -> bool:
        root_i = self.find(i)
        root_j = self.find(j)
        if root_i != root_j:
            self.parent[root_i] = root_j
            self.num_components -= 1
            return True
        return False
        
    def get_cluster_sizes(self) -> List[int]:
        sizes: Dict[int, int] = {}
        for k in range(len(self.parent)):
            root = self.find(k)
            sizes[root] = sizes.get(root, 0) + 1
        return sorted(sizes.values(), reverse=True)

def solve(input_file: str, connection_limit: int = 1000) -> Tuple[int, int]:
    points = read_points(input_file)
    n = len(points)
    
    # Pre-unpack coordinates to avoid repeated repetitive indexing inside the inner loop
    # points structure is [(x, y, z), ...]
    # Flattening to parallel arrays might be faster: xs, ys, zs
    pairs = []
    for i in range(n):
        for j in range(i + 1, n):
            p1 = points[i]
            p2 = points[j]
            dist_sq = (p1[0] - p2[0])**2 + (p1[1] - p2[1])**2 + (p1[2] - p2[2])**2
            pairs.append((dist_sq, i, j))
            
    pairs.sort(key=lambda x: x[0])
    
    uf = UnionFind(n)
    
    part1_result = 0
    part2_result = 0
    part1_done = False
    
    connections_made = 0
    
    for _, i, j in pairs:
        # Connect nodes (Kruskal's-ish, but processing all top K for Part 1)
        
        # Part 1 Logic: Just blindly connect top 'connection_limit' closest pairs?
        # The prompt implied iterating closest. 
        # But we only count *successful unions* usually? 
        # "connect together the 1000 pairs... which are closest".
        # If A-B are already connected via C, redundant connection?
        # The previous solution processed exactly 'limit' pairs from the SORTED LIST.
        # It checked union AFTER counting it as "processed connection".
        
        is_new_connection = uf.union(i, j)
        connections_made += 1
        
        if connections_made == connection_limit and not part1_done:
            sizes = uf.get_cluster_sizes()
            p1_prod = 1
            for s in sizes[:3]:
                p1_prod *= s
            part1_result = p1_prod
            part1_done = True
            
        if uf.num_components == 1:
            p1_x = points[i][0]
            p2_x = points[j][0]
            part2_result = p1_x * p2_x
            break
            
    return part1_result, part2_result

def main():
    parser = argparse.ArgumentParser(description='AoC 2025 Day 8 Solution')
    parser.add_argument('input_file', nargs='?', default='input.txt', help='Input file path')
    parser.add_argument('--limit', type=int, default=1000, help='Connection limit for Part 1')
    args = parser.parse_args()

    p1, p2 = solve(args.input_file, args.limit)
    print(f"Part 1 - Product: {p1}")
    print(f"Part 2 - X product: {p2}")

if __name__ == "__main__":
    main()
