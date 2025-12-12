import sys
import argparse
from typing import List, Tuple, Dict, Set

def parse_points(input_file: str) -> List[Tuple[int, int]]:
    """Parses points from the input file."""
    try:
        with open(input_file, 'r') as f:
            return [tuple(map(int, line.strip().split(','))) for line in f if line.strip()]
    except FileNotFoundError:
        print(f"Error: {input_file} not found")
        sys.exit(1)

def compress_coordinates(points: List[Tuple[int, int]]) -> Tuple[Dict[int, int], Dict[int, int], int, int]:
    """Compresses large coordinates into a grid for scanning."""
    xs = sorted(dict.fromkeys(p[0] for p in points))
    ys = sorted(dict.fromkeys(p[1] for p in points))
    
    # Map original coords to compressed grid indices.
    # 2*i + 1 places coordinates on odd indices, leaving even indices for intervals.
    map_x = {x: 2 * i + 1 for i, x in enumerate(xs)}
    map_y = {y: 2 * i + 1 for i, y in enumerate(ys)}
    
    width = 2 * len(xs) + 2
    height = 2 * len(ys) + 2
    
    return map_x, map_y, width, height

def build_grid(points: List[Tuple[int, int]], map_x: Dict[int, int], map_y: Dict[int, int], width: int, height: int) -> List[List[int]]:
    """Builds the compressed grid: 0=Internal?, 1=Boundary, 2=Outside."""
    grid = [[0] * width for _ in range(height)]
    _draw_boundary(grid, points, map_x, map_y)
    _flood_fill_outside(grid, width, height)
    return grid

def _draw_boundary(grid: List[List[int]], points: List[Tuple[int, int]], map_x: Dict[int, int], map_y: Dict[int, int]):
    """Draws the polygon boundary on the grid."""
    n = len(points)
    for i in range(n):
        p1 = points[i]
        p2 = points[(i + 1) % n]
        
        gx1, gy1 = map_x[p1[0]], map_y[p1[1]]
        gx2, gy2 = map_x[p2[0]], map_y[p2[1]]
        
        if gx1 == gx2: # Vertical
            ymin, ymax = min(gy1, gy2), max(gy1, gy2)
            for y in range(ymin, ymax + 1):
                grid[y][gx1] = 1
        elif gy1 == gy2: # Horizontal
            xmin, xmax = min(gx1, gx2), max(gx1, gx2)
            for x in range(xmin, xmax + 1):
                grid[gy1][x] = 1

def _flood_fill_outside(grid: List[List[int]], width: int, height: int):
    """Flood fills the outside area with 2."""
    queue = [(0, 0)]
    grid[0][0] = 2
    dirs = [(0, 1), (0, -1), (1, 0), (-1, 0)]
    
    while queue:
        cx, cy = queue.pop()
        for dx, dy in dirs:
            nx, ny = cx + dx, cy + dy
            if 0 <= nx < width and 0 <= ny < height and grid[ny][nx] == 0:
                grid[ny][nx] = 2
                queue.append((nx, ny))

def solve(input_file: str) -> Tuple[int, int]:
    points = parse_points(input_file)
    n = len(points)
    
    map_x, map_y, width, height = compress_coordinates(points)
    grid = build_grid(points, map_x, map_y, width, height)
    
    # Build Prefix Sum for validity check
    # Valid (1) if not Outside (2), i.e., Boundary (1) or Inside (0)
    P = [[0] * (width + 1) for _ in range(height + 1)]
    for y in range(height):
        row_sum = 0
        grid_row = grid[y] # optimization: local var
        for x in range(width):
            is_valid = 1 if grid_row[x] != 2 else 0
            row_sum += is_valid
            P[y+1][x+1] = P[y][x+1] + row_sum
    

    
    max_area_p1 = 0
    max_area_p2 = 0
    
    # Precompute mapped coordinates to avoid dict lookup in loop
    # Structure: (x, y, gx, gy)
    precomputed_points = []
    for p in points:
        precomputed_points.append((p[0], p[1], map_x[p[0]], map_y[p[1]]))
        
    max_area_p1 = 0
    max_area_p2 = 0
    
    # Inline loop optimization
    for i in range(n):
        p1_data = precomputed_points[i]
        x1, y1, gx1, gy1 = p1_data
        
        for j in range(i + 1, n):
            p2_data = precomputed_points[j]
            x2, y2, gx2, gy2 = p2_data
            
            # --- Part 1 Check ---
            if x1 > x2: wd = x1 - x2 + 1
            else: wd = x2 - x1 + 1
            
            if y1 > y2: ht = y1 - y2 + 1
            else: ht = y2 - y1 + 1
            
            area = wd * ht
            if area > max_area_p1:
                max_area_p1 = area
            
            # --- Part 2 Check ---
            # Inline _check_part2 logic
            if gx1 < gx2: g_xmin, g_xmax = gx1, gx2
            else: g_xmin, g_xmax = gx2, gx1
            
            if gy1 < gy2: g_ymin, g_ymax = gy1, gy2
            else: g_ymin, g_ymax = gy2, gy1
            
            # valid_cells calculation using Prefix Sum P
            # Note: P indices were +1 shifted vs grid indices.
            p_ymax_xmax = P[g_ymax+1][g_xmax+1]
            p_ymin_xmax = P[g_ymin][g_xmax+1]
            p_ymax_xmin = P[g_ymax+1][g_xmin]
            p_ymin_xmin = P[g_ymin][g_xmin]
            
            valid_cells = p_ymax_xmax - p_ymin_xmax - p_ymax_xmin + p_ymin_xmin
            
            # Check if all cells in range are valid
            g_wd = g_xmax - g_xmin + 1
            g_ht = g_ymax - g_ymin + 1
            total_cells = g_wd * g_ht
            
            if valid_cells == total_cells:
                if area > max_area_p2:
                    max_area_p2 = area
                    
    return max_area_p1, max_area_p2



def main():
    parser = argparse.ArgumentParser(description='AoC 2025 Day 9 Solution')
    parser.add_argument('input_file', nargs='?', default='input.txt', help='Input file path')
    args = parser.parse_args()

    p1, p2 = solve(args.input_file)
    print(f"Max Area Part 1: {p1}")
    print(f"Max Area Part 2: {p2}")

if __name__ == "__main__":
    main()
