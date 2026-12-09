import os
import sys

# A maze is copied into a flat grid padded with '#' on all sides, so
# every neighbour index of a grid cell lands on a real byte and the
# border reads as a wall: no bounds checks in the search loops.
# The padded grid holds only '.', '#', 'S' and 'E', so a wall test is
# one byte comparison (g[v] != 35). Stride is cols+2; neighbours are
# +/-1 and +/-stride.


def _solve_plain(g, s, e, w, n):
    """Layer-by-layer BFS from S; E is reported when first popped."""
    dist = [-1] * n
    dist[s] = 0
    cur = [s]
    d = 0
    while cur:
        d += 1
        nxt = []
        ap = nxt.append
        for u in cur:
            if u == e:
                return d - 1
            v = u - 1
            if dist[v] < 0 and g[v] != 35:
                dist[v] = d
                ap(v)
            v = u + 1
            if dist[v] < 0 and g[v] != 35:
                dist[v] = d
                ap(v)
            v = u - w
            if dist[v] < 0 and g[v] != 35:
                dist[v] = d
                ap(v)
            v = u + w
            if dist[v] < 0 and g[v] != 35:
                dist[v] = d
                ap(v)
        cur = nxt
    return -1


def _solve_bi(g, s, e, w, n):
    """Bidirectional layer-by-layer BFS.

    One distance array, sign-encoded: >0 is S-distance+1, <0 is
    -(E-distance+1), 0 unvisited, so one lookup per neighbour serves
    the unvisited check, the wall check and the meeting check. The
    side with the smaller depth expands; the loop stops once the two
    depths sum to the best meeting found, since no shorter path can
    still be undiscovered then.
    """
    dist = [0] * n
    dist[s] = 1
    dist[e] = -1
    fs = [s]
    fe = [e]
    dfs = 0
    dfe = 0
    best = 1 << 30
    while fs and fe and dfs + dfe < best:
        if dfs + 1 < best and (dfe + 1 >= best or dfs <= dfe):
            d = dfs + 1
            d1 = d + 1
            nxt = []
            ap = nxt.append
            for u in fs:
                v = u - 1
                dv = dist[v]
                if dv == 0:
                    if g[v] != 35:
                        dist[v] = d1
                        ap(v)
                elif dv < 0:
                    c = d - dv - 1
                    if c < best:
                        best = c
                v = u + 1
                dv = dist[v]
                if dv == 0:
                    if g[v] != 35:
                        dist[v] = d1
                        ap(v)
                elif dv < 0:
                    c = d - dv - 1
                    if c < best:
                        best = c
                v = u - w
                dv = dist[v]
                if dv == 0:
                    if g[v] != 35:
                        dist[v] = d1
                        ap(v)
                elif dv < 0:
                    c = d - dv - 1
                    if c < best:
                        best = c
                v = u + w
                dv = dist[v]
                if dv == 0:
                    if g[v] != 35:
                        dist[v] = d1
                        ap(v)
                elif dv < 0:
                    c = d - dv - 1
                    if c < best:
                        best = c
            fs = nxt
            dfs = d
        else:
            d = dfe + 1
            d1 = -(d + 1)
            nxt = []
            ap = nxt.append
            for u in fe:
                v = u - 1
                dv = dist[v]
                if dv == 0:
                    if g[v] != 35:
                        dist[v] = d1
                        ap(v)
                elif dv > 0:
                    c = d + dv - 1
                    if c < best:
                        best = c
                v = u + 1
                dv = dist[v]
                if dv == 0:
                    if g[v] != 35:
                        dist[v] = d1
                        ap(v)
                elif dv > 0:
                    c = d + dv - 1
                    if c < best:
                        best = c
                v = u - w
                dv = dist[v]
                if dv == 0:
                    if g[v] != 35:
                        dist[v] = d1
                        ap(v)
                elif dv > 0:
                    c = d + dv - 1
                    if c < best:
                        best = c
                v = u + w
                dv = dist[v]
                if dv == 0:
                    if g[v] != 35:
                        dist[v] = d1
                        ap(v)
                elif dv > 0:
                    c = d + dv - 1
                    if c < best:
                        best = c
            fe = nxt
            dfe = d
    return best if best < 1 << 30 else -1


def _solve_one(data, pos, rows, cols):
    """Shortest 4-directional path length from S to E, or -1."""
    w = cols + 2
    n = (rows + 2) * w
    grid = bytearray(b"#" * n)
    src_w = cols + 1
    for r in range(rows):
        a = pos + r * src_w
        grid[(r + 1) * w + 1:(r + 1) * w + 1 + cols] = data[a:a + cols]
    s = grid.find(b"S")
    e = grid.find(b"E")
    # Wall-heavy mazes (corridors, dense walls) are fastest with a
    # plain BFS: bidirectional search visits the same cells there at
    # higher per-cell cost. Open mazes and walled-off exits are
    # fastest bidirectional: it explores about half the cells, and
    # stops as soon as the trapped side's frontier empties. The cut
    # is at 35% walls; near it both are equally fast, so a wrong
    # pick there costs nothing.
    rs = sorted({0, 1, rows // 4, rows // 4 + 1,
                 rows // 2, rows // 2 + 1, rows - 2, rows - 1}
                & set(range(rows)))
    swalls = 0
    for r in rs:
        swalls += grid[(r + 1) * w + 1:(r + 1) * w + 1 + cols].count(35)
    if swalls * 20 > 7 * len(rs) * cols:
        return _solve_plain(grid, s, e, w, n)
    return _solve_bi(grid, s, e, w, n)


def solve(data):
    pos = 0
    nl = data.find(b"\n", pos)
    t = int(data[pos:nl])
    pos = nl + 1
    out = []
    for _ in range(t):
        nl = data.find(b"\n", pos)
        sp = data.find(b" ", pos, nl)
        rows = int(data[pos:sp])
        cols = int(data[sp + 1:nl])
        pos = nl + 1
        out.append(str(_solve_one(data, pos, rows, cols)))
        pos += rows * (cols + 1)
    return "\n".join(out) + "\n"


def main():
    in_path = None
    out_path = None
    if len(sys.argv) > 1:
        in_path = sys.argv[1]
        out_path = sys.argv[2] if len(sys.argv) > 2 else None
    else:
        # The harness mounts the case at /input and collects /output;
        # on the process driver those mounts are host directories named
        # by MAKEFUN_INPUT_DIR / MAKEFUN_OUTPUT_DIR instead.
        in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
        out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
        try:
            names = os.listdir(in_dir)
        except OSError:
            names = []
        ins = [nm for nm in names if nm.endswith(".in")]
        if ins:
            in_path = os.path.join(in_dir, ins[0])
            out_path = os.path.join(out_dir, ins[0][:-3] + ".out")
    if in_path is None:
        raw = sys.stdin.buffer.read()
        sys.stdout.write(solve(raw))
        return
    with open(in_path, "rb") as f:
        raw = f.read()
    result = solve(raw)
    if out_path is None:
        sys.stdout.write(result)
        return
    os.makedirs(os.path.dirname(out_path) or ".", exist_ok=True)
    with open(out_path, "w") as f:
        f.write(result)


if __name__ == "__main__":
    main()
