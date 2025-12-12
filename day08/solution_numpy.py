import sys
import os

try:
    import numpy as np
except ImportError:
    print("Error: This solution requires numpy. Please install it with 'pip install numpy'.")
    sys.exit(1)

def solve(input_file, connection_limit):
    # Read points
    with open(input_file, 'r') as f:
        points = [list(map(int, line.strip().split(','))) for line in f if line.strip()]
    
    # Convert to numpy array
    pts = np.array(points, dtype=np.int64)
    n = len(pts)

    # Compute pairwise squared Euclidean distances using broadcasting
    # shape: (n, 1, 3) - (1, n, 3) -> (n, n, 3)
    # This might use ~24MB for N=1000 (int64), which is fine.
    diff = pts[:, np.newaxis, :] - pts[np.newaxis, :, :]
    dist_sq = np.sum(diff**2, axis=-1)

    # Get upper triangle indices (k=1 to exclude diagonal)
    # indices i and j
    rows, cols = np.triu_indices(n, k=1)
    
    # Get corresponding distances
    pair_dists = dist_sq[rows, cols]
    
    # Sort indices by distance
    # argsort returns indices that sort the array
    sorted_idx = np.argsort(pair_dists)
    
    # Reorder rows and cols based on sorted distances
    rows = rows[sorted_idx]
    cols = cols[sorted_idx]
    
    # DSU Implementation
    parent = np.arange(n, dtype=np.int32)
    
    def find(i):
        # Iterative path compression
        root = i
        while root != parent[root]:
            root = parent[root]
        
        # Compression
        curr = i
        while curr != root:
            nxt = parent[curr]
            parent[curr] = root
            curr = nxt
        return root

    num_components = n
    connections_made = 0
    
    # Iterate through sorted edges
    # We iterate over the indices of the sorted arrays
    for k in range(len(rows)):
        u, v = rows[k], cols[k]
        
        root_u = find(u)
        root_v = find(v)
        
        if root_u != root_v:
            parent[root_u] = root_v
            num_components -= 1
            connections_made += 1
            
            if connections_made == connection_limit:
                # Calculate circuit sizes
                # Using numpy unique/bincount for speed counting
                # First, compress all paths
                for idx in range(n):
                    find(idx)
                
                # Now parent array contains roots (mostly)
                # re-find all to be sure
                final_roots = np.array([find(i) for i in range(n)])
                
                _, counts = np.unique(final_roots, return_counts=True)
                counts.sort() # In-place sort ascending
                
                # Take top 3 (last 3)
                largest = counts[-3:][::-1] # Reverse to desc
                product = np.prod(largest)
                
                print(f"Part 1 - Largest circuits: {list(largest)}")
                print(f"Part 1 - Product: {product}")

            if num_components == 1:
                p1_x = pts[u, 0]
                p2_x = pts[v, 0]
                print(f"Part 2 - Last connection: {tuple(pts[u])} and {tuple(pts[v])}")
                print(f"Part 2 - X product: {int(p1_x) * int(p2_x)}")
                break

if __name__ == "__main__":
    input_file = "input.txt"
    limit = 1000
    
    if len(sys.argv) >= 3:
        input_file = sys.argv[1]
        limit = int(sys.argv[2])
    
    if os.path.exists(input_file):
        solve(input_file, limit)
    else:
        print(f"Error: {input_file} not found.")
        sys.exit(1)
