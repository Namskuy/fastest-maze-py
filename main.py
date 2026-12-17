# Hybrid exact maze solver: monotone DP, bitset BFS, bidirectional BFS.
import os

TAB = bytes.maketrans(b'#\n.SE', b'00111')


def monotone(m, st, sr, sc, er, ec, dist):
    # Exact shortcut: a shortest path has length == Manhattan distance
    # iff a monotone path (only steps toward E) exists. Row-by-row
    # bitset DP over the S-E rectangle; horizontal propagation inside
    # a row uses doubling shifts masked by contiguous open runs.
    if sr == er or sc == ec:
        lo = sr * st + sc
        hi = er * st + ec
        if lo > hi:
            lo, hi = hi, lo
        return dist if 35 not in m[lo:hi + 1] else None
    rstep = 1 if er > sr else -1
    cstep = 1 if ec > sc else -1
    c1, c2 = (sc, ec) if sc < ec else (ec, sc)
    width = c2 - c1 + 1
    reach = 1 << (width - 1 - (sc - c1))
    pos = sr * st + c1
    r = sr
    while True:
        open_mask = int(m[pos:pos + width].translate(TAB), 2)
        x = reach & open_mask
        if not x:
            return None
        if x != open_mask:
            mask = open_mask
            k = 1
            if cstep > 0:
                while k < width:
                    x |= (x >> k) & mask
                    mask &= mask >> k
                    k <<= 1
            else:
                while k < width:
                    x |= (x << k) & mask
                    mask &= mask << k
                    k <<= 1
        if r == er:
            return dist if (x >> (width - 1 - (ec - c1))) & 1 else None
        reach = x
        r += rstep
        pos += rstep * st


def bitset(m, st, s, e, abort):
    # Level BFS over one Python int: bit per cell, newline column is a
    # wall bit so left/right shifts never wrap rows. Reversed when E is
    # in the second half so the target bit is a small int (cheap &).
    length = len(m)
    if e > length // 2:
        m = m[::-1]
        s = length - 1 - s
        e = length - 1 - e
    rem = int(m.translate(TAB), 2)
    front = 1 << (length - 1 - s)
    target = 1 << (length - 1 - e)
    rem ^= front
    d = 0
    while front:
        d += 1
        front = ((front << 1) | (front >> 1) |
                 (front << st) | (front >> st)) & rem
        if front & target:
            return d
        rem ^= front
        if abort:
            if d == 64:
                if front.bit_count() < max(6, length // 10000):
                    return None
            elif d == 256:
                if front.bit_count() < length // 2500:
                    return None
            elif d & 255 == 0:
                # Chamber-then-corridor trap: frontier was large at the
                # early checks, then collapses to a corridor with most
                # of the grid still unvisited. Bail to bidirectional.
                if front.bit_count() <= 32 and rem.bit_count() > 30000:
                    return None
    return -1


def bidir(m, st, s, e):
    # Bidirectional level BFS on a byte grid; the newline column and
    # padded top/bottom rows are walls, so no bounds checks. Always
    # expand the smaller frontier (corridors and small enclosed
    # components finish from the cheap side).
    g = bytearray(b'#' * st)
    g += m
    g += b'\n'
    g += b'#' * st
    s += st
    e += st
    g[s] = 1
    g[e] = 2
    fa = [s]
    fb = [e]
    da = db = 0
    while fa and fb:
        if len(fa) <= len(fb):
            da += 1
            nf = []
            ap = nf.append
            best = 0
            for p in fa:
                nb = p - 1
                c = g[nb]
                if c == 46:
                    g[nb] = 1
                    ap(nb)
                elif c == 2:
                    best = da + db
                nb = p + 1
                c = g[nb]
                if c == 46:
                    g[nb] = 1
                    ap(nb)
                elif c == 2:
                    best = da + db
                nb = p - st
                c = g[nb]
                if c == 46:
                    g[nb] = 1
                    ap(nb)
                elif c == 2:
                    best = da + db
                nb = p + st
                c = g[nb]
                if c == 46:
                    g[nb] = 1
                    ap(nb)
                elif c == 2:
                    best = da + db
            if best:
                return best
            fa = nf
        else:
            db += 1
            nf = []
            ap = nf.append
            best = 0
            for p in fb:
                nb = p - 1
                c = g[nb]
                if c == 46:
                    g[nb] = 2
                    ap(nb)
                elif c == 1:
                    best = da + db
                nb = p + 1
                c = g[nb]
                if c == 46:
                    g[nb] = 2
                    ap(nb)
                elif c == 1:
                    best = da + db
                nb = p - st
                c = g[nb]
                if c == 46:
                    g[nb] = 2
                    ap(nb)
                elif c == 1:
                    best = da + db
                nb = p + st
                c = g[nb]
                if c == 46:
                    g[nb] = 2
                    ap(nb)
                elif c == 1:
                    best = da + db
            if best:
                return best
            fb = nf
    return -1


def solve(m):
    w = m.find(b'\n')
    if w < 0:
        w = len(m)
    st = w + 1
    s = m.find(b'S')
    e = m.find(b'E')
    sr, sc = divmod(s, st)
    er, ec = divmod(e, st)
    dist = abs(sr - er) + abs(sc - ec)
    if dist == 1:
        return 1
    length = len(m)
    walls = m.count(35)
    if not walls:
        return dist
    rows = (length + 1) // st
    if w <= 2 or rows <= 2:
        return bidir(m, st, s, e)
    if length >= 1500 and dist >= 25:
        ans = monotone(m, st, sr, sc, er, ec, dist)
        if ans is not None:
            return ans
    if length < 4000:
        if dist > length // 3:
            return bidir(m, st, s, e)
        return bitset(m, st, s, e, False)
    if walls * 5 <= length * 2:  # at most ~40% walls: bitset territory
        ans = bitset(m, st, s, e, True)
        if ans is not None:
            return ans
    return bidir(m, st, s, e)


def main():
    in_dir = os.environ.get('MAKEFUN_INPUT_DIR', '/input')
    out_dir = os.environ.get('MAKEFUN_OUTPUT_DIR', '/output')
    name = os.listdir(in_dir)[0]
    with open(os.path.join(in_dir, name), 'rb') as f:
        data = f.read()
    if data.endswith(b'\n'):
        data = data[:-1]
    answers = [str(solve(m)) for m in data.split(b'\n\n')]
    out_name = name[:-3] + '.out' if name.endswith('.in') else name + '.out'
    with open(os.path.join(out_dir, out_name), 'w') as f:
        f.write('\n'.join(answers) + '\n')


if __name__ == '__main__':
    main()
