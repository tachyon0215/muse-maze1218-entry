"""Fastest maze shortest-path solver.

Bidirectional breadth-first search, one level at a time, always expanding
the smaller frontier (in bounded segments, so neither side starves).
The grid is a bytearray in which walls, row ends and the padding rows
above/below are all 0, cells claimed from S are 1, cells claimed from E
are 2, and every still-open cell ('.', 'S', 'E') holds a byte above 2.
Because each side claims exactly the cells within its current radius,
the first time an expanding cell touches a cell claimed by the other
side, the two radii plus the connecting step are the shortest-path
length: any shorter route would already have produced such a touch,
since an unnoticed adjacency between the two claimed regions can only
join their two current frontiers.  A one-cell frontier (a corridor) is
followed in a tight loop instead of rebuilding a list every level.
"""

import os

_TABLE = bytes.maketrans(b"#\n", b"\x00\x00")


def _segment(g, w, front, mark, other, dist, dist_other, other_len):
    """Expand one side for a bounded run of levels.

    Returns the answer (an int) on meeting the other side, else the
    (frontier, distance) pair to resume from.
    """
    budget = 64 + 4 * other_len
    expanded = 0
    while front and len(front) <= other_len and expanded <= budget:
        if len(front) == 1:
            u = front[0]
            steps = 0
            while steps < budget:
                total = dist + dist_other + 1
                nxt = -1
                extra = None
                v = u - 1
                c = g[v]
                if c > 2:
                    g[v] = mark
                    nxt = v
                elif c == other:
                    return total
                v = u + 1
                c = g[v]
                if c > 2:
                    g[v] = mark
                    if nxt < 0:
                        nxt = v
                    elif extra is None:
                        extra = [v]
                    else:
                        extra.append(v)
                elif c == other:
                    return total
                v = u - w
                c = g[v]
                if c > 2:
                    g[v] = mark
                    if nxt < 0:
                        nxt = v
                    elif extra is None:
                        extra = [v]
                    else:
                        extra.append(v)
                elif c == other:
                    return total
                v = u + w
                c = g[v]
                if c > 2:
                    g[v] = mark
                    if nxt < 0:
                        nxt = v
                    elif extra is None:
                        extra = [v]
                    else:
                        extra.append(v)
                elif c == other:
                    return total
                dist += 1
                steps += 1
                if extra is not None:
                    return [nxt] + extra, dist
                if nxt < 0:
                    return [], dist
                u = nxt
            return [u], dist
        expanded += len(front)
        nxt = []
        append = nxt.append
        total = dist + dist_other + 1
        for u in front:
            v = u - 1
            c = g[v]
            if c > 2:
                g[v] = mark
                append(v)
            elif c == other:
                return total
            v = u + 1
            c = g[v]
            if c > 2:
                g[v] = mark
                append(v)
            elif c == other:
                return total
            v = u - w
            c = g[v]
            if c > 2:
                g[v] = mark
                append(v)
            elif c == other:
                return total
            v = u + w
            c = g[v]
            if c > 2:
                g[v] = mark
                append(v)
            elif c == other:
                return total
        front = nxt
        dist += 1
    return front, dist


def solve(block):
    nl = block.find(b"\n")
    stride = nl + 1 if nl >= 0 else len(block) + 1
    pad = b"\x00" * stride
    grid = bytearray(pad)
    grid += block.translate(_TABLE)
    grid += pad
    start = block.find(b"S") + stride
    goal = block.find(b"E") + stride
    grid[start] = 1
    grid[goal] = 2
    front_a = [start]
    front_b = [goal]
    dist_a = 0
    dist_b = 0
    last_a = False
    while front_a and front_b:
        # Expand the smaller frontier; alternate on ties so a corridor
        # walk on one side cannot starve an enclosed other side.
        if len(front_a) < len(front_b) or (len(front_a) == len(front_b) and not last_a):
            result = _segment(grid, stride, front_a, 1, 2, dist_a, dist_b, len(front_b))
            last_a = True
            if type(result) is int:
                return result
            front_a, dist_a = result
        else:
            result = _segment(grid, stride, front_b, 2, 1, dist_b, dist_a, len(front_a))
            last_a = False
            if type(result) is int:
                return result
            front_b, dist_b = result
    return -1


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    name = os.listdir(in_dir)[0]
    with open(os.path.join(in_dir, name), "rb") as f:
        data = f.read()
    answers = [str(solve(block)) for block in data.rstrip(b"\n").split(b"\n\n")]
    out_name = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
    with open(os.path.join(out_dir, out_name), "w") as f:
        f.write("\n".join(answers) + "\n")


if __name__ == "__main__":
    main()
