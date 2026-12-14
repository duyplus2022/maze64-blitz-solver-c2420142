import os

# Translation table: '#' -> '0', '.', 'S', 'E' -> '1'; everything else identity.
_TBL = bytes.maketrans(b"#SE.", b"0111")


def solve_flat(rows, R, C):
    """Unidirectional BFS; best for pure single-path corridors."""
    stride = C + 2
    border = b"#" * stride
    g = bytearray(border)
    for row in rows:
        g += b"#"
        g += row
        g += b"#"
    g += border
    start = g.find(83)
    goal = g.find(69)
    dist = [-1] * len(g)
    dist[start] = 0
    queue = [start]
    append = queue.append
    head = 0
    while head < len(queue):
        p = queue[head]
        head += 1
        d = dist[p] + 1
        nb = p - 1
        if dist[nb] < 0 and g[nb] != 35:
            if nb == goal:
                return d
            dist[nb] = d
            append(nb)
        nb = p + 1
        if dist[nb] < 0 and g[nb] != 35:
            if nb == goal:
                return d
            dist[nb] = d
            append(nb)
        nb = p - stride
        if dist[nb] < 0 and g[nb] != 35:
            if nb == goal:
                return d
            dist[nb] = d
            append(nb)
        nb = p + stride
        if dist[nb] < 0 and g[nb] != 35:
            if nb == goal:
                return d
            dist[nb] = d
            append(nb)
    return -1


def solve_flat_bi(rows, R, C):
    """Bidirectional BFS over a wall-padded byte grid.

    Wins on corridor mazes: the per-cell work stays proportional to the
    two explored balls, while a bit-parallel engine pays per level of
    a very long path.
    """
    stride = C + 2
    border = b"#" * stride
    g = bytearray(border)
    for row in rows:
        g += b"#"
        g += row
        g += b"#"
    g += border
    start = g.find(83)
    goal = g.find(69)
    n = len(g)
    da = [-1] * n
    db = [-1] * n
    da[start] = 0
    db[goal] = 0
    fa = [start]
    fb = [goal]
    la = 0
    lb = 0

    def expand(frontier, dist_self, dist_other, level, g=g, stride=stride):
        nf = []
        append = nf.append
        for p in frontier:
            nb = p - 1
            if dist_self[nb] < 0 and g[nb] != 35:
                if dist_other[nb] >= 0:
                    return None
                dist_self[nb] = level
                append(nb)
            nb = p + 1
            if dist_self[nb] < 0 and g[nb] != 35:
                if dist_other[nb] >= 0:
                    return None
                dist_self[nb] = level
                append(nb)
            nb = p - stride
            if dist_self[nb] < 0 and g[nb] != 35:
                if dist_other[nb] >= 0:
                    return None
                dist_self[nb] = level
                append(nb)
            nb = p + stride
            if dist_self[nb] < 0 and g[nb] != 35:
                if dist_other[nb] >= 0:
                    return None
                dist_self[nb] = level
                append(nb)
        return nf

    while fa and fb:
        if len(fa) <= len(fb):
            la += 1
            fa = expand(fa, da, db, la)
            if fa is None:
                return la + lb
        else:
            lb += 1
            fb = expand(fb, db, da, lb)
            if fb is None:
                return la + lb
    return -1


def solve_maze(rows, R, C):
    """Bidirectional bit-parallel BFS on a padded big-integer board.

    The board is packed with stride C+1: one padding bit after each row
    (always 0) so horizontal shifts can never wrap into the next row.
    Each BFS level is a handful of C-implemented big-int ops and the
    smaller frontier is expanded first. Checkpoints hand corridor-shaped
    mazes (narrow frontier, long remaining path) to the flat engine.
    """
    block = b"0".join(rows)
    open_mask = int(block.translate(_TBL), 2)
    nbits = R * (C + 1) - 1
    s_bit = 1 << (nbits - 1 - block.find(83))  # 'S'
    e_bit = 1 << (nbits - 1 - block.find(69))  # 'E'
    W = C + 1
    open_cells = open_mask.bit_count()

    fa = s_bit
    fb = e_bit
    va = s_bit
    vb = e_bit
    unseen_a = open_mask & ~va
    unseen_b = open_mask & ~vb
    da = 0
    db = 0
    wa = 1
    wb = 1
    steps = 0
    while True:
        if wa <= wb:
            fa = ((fa << 1) | (fa >> 1) | (fa << W) | (fa >> W)) & unseen_a
            if not fa:
                return -1
            da += 1
            va |= fa
            unseen_a ^= fa
            if fa & vb:
                return da + db
            wa = fa.bit_count()
        else:
            fb = ((fb << 1) | (fb >> 1) | (fb << W) | (fb >> W)) & unseen_b
            if not fb:
                return -1
            db += 1
            vb |= fb
            unseen_b ^= fb
            if fb & va:
                return da + db
            wb = fb.bit_count()
        steps += 1
        if steps == 28:
            if wa + wb <= 3:
                return solve_flat(rows, R, C)
        elif steps == 160 or steps == 320:
            w = wa + wb
            if w <= 10:
                visited = va.bit_count() + vb.bit_count()
                if (open_cells - visited) // (w if w else 1) > 120:
                    return solve_flat_bi(rows, R, C)


def solve_batch(data):
    lines = data.split(b"\n")
    t = int(lines[0])
    idx = 1
    answers = []
    for _ in range(t):
        header = lines[idx]
        idx += 1
        sp = header.find(32)
        R = int(header[:sp])
        C = int(header[sp + 1:])
        rows = lines[idx:idx + R]
        idx += R
        answers.append(str(solve_maze(rows, R, C)))
    return "\n".join(answers) + "\n"


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    for fn in sorted(os.listdir(in_dir)):
        if not fn.endswith(".in"):
            continue
        with open(os.path.join(in_dir, fn), "rb") as fh:
            data = fh.read()
        result = solve_batch(data)
        out_path = os.path.join(out_dir, fn[:-3] + ".out")
        with open(out_path, "w") as fh:
            fh.write(result)


if __name__ == "__main__":
    main()
