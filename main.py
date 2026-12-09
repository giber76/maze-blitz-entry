import os
import sys

# Cells that can be stepped on: '.' (46), 'S' (83), 'E' (69).
# Everything else ('#', newline, digits, space) is a wall.
_OPEN = bytes(1 if c in (46, 83, 69) else 0 for c in range(256))


def _solve_one(data, pos, rows, cols):
    """Shortest 4-directional path length from S to E, or -1.

    The maze is copied into a flat grid padded with '#' on all sides,
    so every neighbour index of a grid cell lands on a real byte and
    the border reads as a wall: no bounds checks in the search loop.
    Stride is cols+2; neighbours are +/-1 and +/-stride.
    """
    w = cols + 2
    n = (rows + 2) * w
    grid = bytearray(b"#" * n)
    src_w = cols + 1
    for r in range(rows):
        a = pos + r * src_w
        grid[(r + 1) * w + 1:(r + 1) * w + 1 + cols] = data[a:a + cols]
    s = grid.find(b"S")
    e = grid.find(b"E")
    dist = [-1] * n
    dist[s] = 0
    cur = [s]
    d = 0
    g = grid
    open_ = _OPEN
    while cur:
        d += 1
        nxt = []
        ap = nxt.append
        for u in cur:
            v = u - 1
            if open_[g[v]] and dist[v] < 0:
                if v == e:
                    return d
                dist[v] = d
                ap(v)
            v = u + 1
            if open_[g[v]] and dist[v] < 0:
                if v == e:
                    return d
                dist[v] = d
                ap(v)
            v = u - w
            if open_[g[v]] and dist[v] < 0:
                if v == e:
                    return d
                dist[v] = d
                ap(v)
            v = u + w
            if open_[g[v]] and dist[v] < 0:
                if v == e:
                    return d
                dist[v] = d
                ap(v)
        cur = nxt
    return -1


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
        try:
            names = os.listdir("/input")
        except OSError:
            names = []
        ins = [nm for nm in names if nm.endswith(".in")]
        if ins:
            in_path = os.path.join("/input", ins[0])
            out_path = os.path.join(
                "/output", ins[0][:-3] + ".out"
            )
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
    os.makedirs("/output", exist_ok=True)
    with open(out_path, "w") as f:
        f.write(result)


if __name__ == "__main__":
    main()
