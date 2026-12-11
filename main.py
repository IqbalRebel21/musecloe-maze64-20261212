import os

# Translate table: open cells ('.', 'S', 'E') -> '1', everything else
# (walls '#', row-ending '\n') -> '0'.  Keeping the newline as a wall
# column means the raw block is a grid of width C+1 and left/right
# shifts can never wrap into the neighbouring row.
_TABLE = bytes(49 if c in (46, 83, 69) else 48 for c in range(256))


def flat_bi(block, width):
    """Bidirectional BFS over a flat bytearray grid (walls padded).

    Corridor mazes (serpentine/perfect, about half walls) have very
    long answers, so bitset layer count explodes while each frontier
    is a cell or two; visiting each open cell once in Python wins.
    Marks: 65 = visited from S, 66 = visited from E, 46 = open.
    """
    grid = bytearray(b"#" * width)
    grid += block.replace(b"\n", b"#")
    grid += b"#" * width
    s = grid.find(83)
    e = grid.find(69)
    grid[s] = 65
    grid[e] = 66
    w = width
    fa = [s]
    fb = [e]
    da = 0
    db = 0
    while fa and fb:
        if len(fa) <= len(fb):
            da += 1
            nxt = []
            ap = nxt.append
            for p in fa:
                for q in (p - 1, p + 1, p - w, p + w):
                    v = grid[q]
                    if v == 46:
                        grid[q] = 65
                        ap(q)
                    elif v == 66:
                        return da + db
            fa = nxt
        else:
            db += 1
            nxt = []
            ap = nxt.append
            for p in fb:
                for q in (p - 1, p + 1, p - w, p + w):
                    v = grid[q]
                    if v == 46:
                        grid[q] = 66
                        ap(q)
                    elif v == 65:
                        return da + db
            fb = nxt
    return -1


def solve_maze(block, width):
    """Fewest steps S->E in one maze block (rows joined by '\\n'), or -1.

    Bidirectional breadth-first search where each frontier/visited set
    is one Python int used as a bitset: expanding a whole BFS layer is
    a handful of C-level big-int shifts/ors/ands instead of a Python
    loop over cells.  Bit position of block index i is (len-1-i), so
    int(translated, 2) builds the open-cell mask directly; neighbour
    offsets are +-1 (left/right) and +-width (up/down) either way.
    Sides expand smaller-frontier-first: a walled pocket or a small
    unreachable region exhausts with almost no wasted expansions on
    the other side.  Wall-heavy corridor mazes go to flat_bi.
    """
    rows = len(block) // width
    cells = rows * (width - 1)
    if cells > 900 and block.count(35) * 25 > cells * 11:
        # >44% walls: serpentine/perfect/spiral corridors.
        return flat_bi(block, width)
    total = len(block)
    open_mask = int(block.translate(_TABLE), 2)
    fa = 1 << (total - 1 - block.find(83))   # 'S' frontier
    fb = 1 << (total - 1 - block.find(69))   # 'E' frontier
    va = fa
    vb = fb
    da = 0
    db = 0
    w = width
    while True:
        if fa.bit_count() <= fb.bit_count():
            fa = ((fa << 1) | (fa >> 1) | (fa << w) | (fa >> w)) & (open_mask ^ va)
            if not fa:
                return -1
            da += 1
            if fa & vb:
                return da + db
            va |= fa
        else:
            fb = ((fb << 1) | (fb >> 1) | (fb << w) | (fb >> w)) & (open_mask ^ vb)
            if not fb:
                return -1
            db += 1
            if fb & va:
                return da + db
            vb |= fb


def main():
    name = os.listdir("/input")[0]
    with open("/input/" + name, "rb") as fh:
        data = fh.read()
    nl = data.find(10)
    t = int(data[:nl])
    pos = nl + 1
    out = []
    append = out.append
    for _ in range(t):
        sp = data.find(32, pos)
        nl = data.find(10, sp)
        rows = int(data[pos:sp])
        cols = int(data[sp + 1:nl])
        width = cols + 1
        start = nl + 1
        end = start + rows * width
        append(str(solve_maze(data[start:end], width)))
        pos = end
    try:
        fh = open("/output/" + name[:-3] + ".out", "w")
    except FileNotFoundError:
        os.makedirs("/output", exist_ok=True)
        fh = open("/output/" + name[:-3] + ".out", "w")
    with fh:
        fh.write("\n".join(out))
        fh.write("\n")


if __name__ == "__main__":
    main()
