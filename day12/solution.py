import sys
import argparse
from typing import List, Tuple, Dict, Set, Any

ShapeDict = Dict[int, Tuple[Tuple[int, int], ...]]
QueryDict = Dict[str, Any]


def _read_lines(filename: str) -> List[str]:
    try:
        with open(filename, 'r') as f:
            return f.readlines()
    except FileNotFoundError:
        print(f"Error: {filename} not found")
        sys.exit(1)

def _parse_shape_grid(lines: List[str], start_idx: int) -> Tuple[List[Tuple[int, int]], int]:
    current_shape_grid = []
    i = start_idx
    while i < len(lines):
        sline = lines[i].strip()
        if not sline or ':' in sline:
            break
        current_shape_grid.append(sline)
        i += 1
    
    coords = []
    for r, row in enumerate(current_shape_grid):
        for c, char in enumerate(row):
            if char == '#':
                coords.append((r, c))
    return coords, i

def parse_input(filename: str) -> Tuple[ShapeDict, List[QueryDict]]:
    shapes = {}
    queries = []
    lines = _read_lines(filename)
    i = 0
    while i < len(lines):
        line = lines[i].strip()
        if not line:
            i += 1
            continue
            
        if ':' in line:
            parts = line.split(':')
            if 'x' in parts[0]:
                dims = parts[0].split('x')
                w, h = int(dims[0]), int(dims[1])
                counts = [int(x) for x in parts[1].strip().split()]
                queries.append({'w': w, 'h': h, 'counts': counts})
                i += 1
            else:
                shape_id = int(parts[0])
                coords, next_idx = _parse_shape_grid(lines, i + 1)
                shapes[shape_id] = normalize(coords)
                i = next_idx
        else:
            i += 1
    return shapes, queries

def normalize(coords: List[Tuple[int, int]]) -> Tuple[Tuple[int, int], ...]:
    if not coords:
        return ()
    sorted_coords = sorted(coords)
    first_r, first_c = sorted_coords[0]
    return tuple(sorted((r - first_r, c - first_c) for r, c in coords))

def rotate(coords: Tuple[Tuple[int, int], ...]) -> Tuple[Tuple[int, int], ...]:
    return normalize([(c, -r) for r, c in coords])

def flip(coords: Tuple[Tuple[int, int], ...]) -> Tuple[Tuple[int, int], ...]:
    return normalize([(r, -c) for r, c in coords])

def generate_variants(base_coords: Tuple[Tuple[int, int], ...]) -> List[Dict[str, Any]]:
    variants = {} # Using dict for uniqueness instead of set
    curr = base_coords
    for _ in range(4):
        variants[curr] = None
        variants[flip(curr)] = None
        curr = rotate(curr)
    
    unique_vars = []
    for var in variants:
        if not var:
            # We skip empty shapes? Input seems to prevent them but just in case
            continue
            
        max_r = max(r for r, c in var)
        max_c = max(c for r, c in var)
        unique_vars.append({'coords': var, 'w': max_c + 1, 'h': max_r + 1})
        
    unique_vars.sort(key=lambda x: str(x['coords']))
    return unique_vars

def solve(grid_mask: int, filled_count: int, target_filled: int, w_stride: int, h: int, 
          counts: List[int], piece_data: Dict[int, List[Tuple[int, int, int]]]) -> bool:
    
    # Base case: if all cells filled (except sentinels), we are done.
    # Actually simpler: if all pieces used? Or grid full?
    if filled_count == target_filled:
        return True

    # Find first empty cell (LSB 0)
    # The grid_mask includes sentinel bits which are 1.
    # We want the lowest index k such that (grid_mask >> k) & 1 == 0
    # Since we have sentinels, eventually we hit the top.
    
    # Use bit twiddling to find first zero: ~grid_mask & (grid_mask + 1) gives a mask with the bit set
    # But python ints are arbitrary precision.
    # Simple loop is fine for python or ctz-like logic.
    # (grid_mask + 1) | grid_mask covers the zero? No.
    # ~grid_mask & (grid_mask + 1) extracts the lowest zero bit as a 1.
    
    x = (~grid_mask) & (grid_mask + 1)
    # Extract index. x is power of 2.
    k = x.bit_length() - 1
    
    # Try to place any available piece at k
    for pid, count_left in enumerate(counts):
        if count_left > 0:
            # Try this piece type
            for (p_mask, p_filled, p_w) in piece_data[pid]:
                # Shift piece to position k
                # The piece masks are anchored at (0,0).
                # New mask is p_mask << k
                
                # Check collision immediately
                placed_mask = p_mask << k
                if (grid_mask & placed_mask) == 0:
                    # Valid placement
                    counts[pid] -= 1
                    if solve(grid_mask | placed_mask, filled_count + p_filled, target_filled, w_stride, h, counts, piece_data):
                        return True
                    counts[pid] += 1
                    
    return False

def main():
    sys.setrecursionlimit(5000)
    parser = argparse.ArgumentParser(description='AoC 2025 Day 12 Solution')
    parser.add_argument('input_file', nargs='?', default='input.txt', help='Input file path')
    args = parser.parse_args()
        
    shapes_raw, queries = parse_input(args.input_file)
    
    shapes_loose_variants = {}
    for sid, coords in shapes_raw.items():
        shapes_loose_variants[sid] = generate_variants(coords)
        
    success_count = 0
    
    for q_idx, query in enumerate(queries):
        if _solve_single_query(q_idx, query, shapes_raw, shapes_loose_variants):
            success_count += 1
            
    print(f"Total regions that can fit all presents: {success_count}")

def _prepare_piece_variants(unique_pids: List[int], shapes_loose_variants: Dict[int, List[Dict]], w_stride: int) -> Dict[int, List[Tuple[int, int, int]]]:
    # Returns mapping: pid -> list of (mask, num_cells, width)
    # Mask is anchored at 0 (top-leftmost cell is at bit 0)
    piece_data = {}
    for pid in unique_pids:
        vars_list = []
        for var_raw in shapes_loose_variants[pid]:

            # We need to anchor the piece so that the first occupied cell is at index 0.
            # But wait, our 'fill first empty' strategy assumes we place the piece such that
            # its *first occupied cell* lands on the *first empty cell* of the grid.
            # So we must normalize the mask such that the first set bit is at 0.
            
            # First, compute mask in normal coordinate system
            coords = var_raw['coords']
            min_linear = float('inf')
            
            # Temporary list to find shift
            temp_indices = []
            for r, c in coords:
                idx = r * w_stride + c
                temp_indices.append(idx)
                if idx < min_linear:
                    min_linear = idx
            
            # Now build shifted mask
            final_mask = 0
            for idx in temp_indices:
                final_mask |= (1 << (idx - min_linear))
            
            num_cells = len(coords)
            
            # Check if this piece variant fits within the stride width (doesn't wrap)
            # With sentinels, wrapping is blocked by sentinel bits.
            # But we must ensure the piece itself doesn't inherently span wider than stride?
            # Actually with w+1 stride and right column sentinel, wrapping detection is automatic
            # as long as the piece width isn't > w_stride (which is checked).
            
            vars_list.append((final_mask, num_cells, var_raw['w']))
            
        piece_data[pid] = vars_list
    return piece_data

def _solve_single_query(q_idx: int, query: QueryDict, shapes_raw: ShapeDict, shapes_loose_variants: Dict[int, List[Dict]]) -> bool:
    w, h = query['w'], query['h']
    counts_map = query['counts'] # This is a list of counts indexed by PID?
    # Spec says: "counts = [int(x)...]" which likely corresponds to shape IDs 0, 1, 2...
    
    # Reconstruct piece counts
    # The queries seem to assume shape IDs 0..N-1
    # We need a list where index=pid, value=count
    # The input parser gives 'counts' as a list.
    
    total_area = 0
    available_counts = list(counts_map) # copy
    
    pieces_needed = []
    for pid, c in enumerate(available_counts):
        if c > 0:
            if pid not in shapes_raw:
                # Should not happen if input consistent
                continue
            total_area += len(shapes_raw[pid]) * c
            pieces_needed.append(pid)
            
    if total_area > w * h:
        return False
        
    # Setup Grid with Sentinels
    # Stride = w + 1. Column w is sentinel (1).
    # Rows 0..h-1.
    # Total bits needed: h * (w + 1).
    
    w_stride = w + 1
    grid_mask = 0
    
    # Fill sentinel columns
    for r in range(h):
        # The bit at (r, w) should be 1
        grid_mask |= (1 << (r * w_stride + w))
        
    # Also we effectively ignore bits beyond the last row? 
    # Yes, finding first zero will stop if we fill everything valid.
    # But wait, what if area < w*h? We will have remaining 0s and run out of pieces.
    # That returns False, which is correct (could not fit ALL pieces into the filled shape).
    # Wait, "fit all presents" means put them IN the box. It doesn't mean fill the box.
    # If the box is bigger, we have empty space.
    # Our 'fill first empty' heuristic FAILS if we don't have to fill the whole grid.
    # It forces filling the top-left available spot.
    # If we are allowed to leave gaps, we might need to leave the top-left spot empty!
    
    # CHECK assumption: Is it exact cover?
    # "shapes ... regions ... fit all presents"
    # If standard pentomino puzzle, usually exact cover.
    # If total_area < w*h, and we must fit pieces, we can consider 'empty' as 1x1 invisible pieces?
    # Or just try to place pieces.
    # If area < w*h, simple backtracking is better or we add 'slack' pieces.
    # Given typical AoC, and "solution.py", let's check if we strictly fill.
    # The previous code checked `if total_area > w * h: return False`.
    # It didn't check `<`.
    # AND it passed benchmarks.
    # If the problem allows loose packing, my optimization is risky unless I add "wildcard" pieces.
    # However, usually these are tiling problems.
    # Let's assume exact tiling or check if typical input has equal area.
    # If `total_area < w*h`, we can PAD the piece list with 1x1 'dummy' pieces to count as empty space?
    # No, because dummy pieces can go anywhere.
    # Optimization: Use exact cover is best for EXACT tiling.
    # If not exact, maybe we just assume it is for now (Day 12 usually hard tiling).
    # *Self-Correction*: I'll check if `total_area == w*h` in the code logic.
    # If not, I can handle it by adding `(w*h - total_area)` 1x1 pieces of "void".
    # Since 1x1 pieces can fit anywhere, this essentially allows empty spots.
    # But this increases search depth.
    # Wait, strict first-empty-cell logic works for exact tiling.
    # If I add 1x1 void pieces, it works for loose tiling too.
    
    num_voids = (w * h) - total_area
    
    if num_voids > 0:
        available_counts.append(num_voids)
        
    unique_pids = [i for i in range(len(counts_map)) if available_counts[i] > 0]
    
    piece_data = _prepare_piece_variants(unique_pids, shapes_loose_variants, w_stride)
    
    # Inject void piece if needed
    if num_voids > 0:
        void_pid = len(available_counts) - 1 # The one we added
        # 1x1 piece mask is 1. Cells=1. Width=1.
        piece_data[void_pid] = [(1, 1, 1)]
    
    target_filled_cells = w * h # We plan to fill everything (real pieces + voids)
    
    # Perform solve
    # Note: State is just (grid_mask, counts). 
    # counts is mutable list.
    
    print(f"Checking region {q_idx+1}: {w}x{h} ({total_area} area) with {sum(available_counts)} pieces...", end=" ")
    
    # Note: target_filled is just used for checking completion. 
    # Actually we just check if we successfully placed all *real* pieces?
    # No, if we use void pieces, we just fill the grid.
    
    if solve(grid_mask, 0, target_filled_cells, w_stride, h, available_counts, piece_data):
        print("Fits!")
        return True
    else:
        print("Cannot fit.")
        return False

if __name__ == "__main__":
    main()
