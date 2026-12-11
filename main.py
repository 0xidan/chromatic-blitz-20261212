#!/usr/bin/env python3
"""Exact chromatic number for batches of small graphs (N <= 32, T <= 64).

Method, per connected component:
  * upper bound from DSATUR greedy colouring,
  * lower bound from a greedy clique grown from the highest-degree starts,
  * if they differ, DSATUR branch-and-bound decides k-colourability for
    k = lower, lower+1, ... until one succeeds (that k is exact).

Reads /input/<id>.in -> /output/<id>.out when such files exist (grader
protocol); otherwise reads stdin and writes stdout (public sample).
Standard library only.
"""
import os
import sys
sys.setrecursionlimit(10000)


def greedy_clique(adj, deg, n):
    """Largest clique found by greedy growth from a few high-degree starts."""
    order = sorted(range(n), key=lambda v: -deg[v])
    best = 0
    # A clique through the top vertex bounds every later start, so a handful
    # of starts is enough in practice; cap the work for dense graphs.
    for s in order[:6]:
        if deg[s] + 1 <= best:
            break
        cand = adj[s]
        size = 1
        while cand:
            # extend with the candidate of highest degree inside cand
            v = -1
            vd = -1
            c = cand
            while c:
                lsb = c & -c
                u = lsb.bit_length() - 1
                d = bin(adj[u] & cand).count("1")
                if d > vd:
                    vd = d
                    v = u
                c ^= lsb
            size += 1
            cand &= adj[v]
        if size > best:
            best = size
    return best


def dsatur_greedy(adj, deg, n):
    """DSATUR heuristic colouring; returns number of colours used."""
    color = [-1] * n
    nmask = [0] * n          # colours present among neighbours
    sat = [0] * n
    for _ in range(n):
        v = -1
        key = -1
        for u in range(n):
            if color[u] < 0:
                k = sat[u] * 64 + deg[u]
                if k > key:
                    key = k
                    v = u
        m = nmask[v]
        c = 0
        while m >> c & 1:
            c += 1
        color[v] = c
        bit = 1 << c
        nb = adj[v]
        while nb:
            lsb = nb & -nb
            u = lsb.bit_length() - 1
            if not nmask[u] & bit:
                nmask[u] |= bit
                sat[u] += 1
            nb ^= lsb
    return max(color) + 1 if n else 0


def k_colorable(adj, deg, n, k):
    """DSATUR branch-and-bound decision: is the graph k-colourable?"""
    full = (1 << k) - 1
    color = [-1] * n
    nmask = [0] * n
    sat = [0] * n

    def search(colored, used):
        if colored == n:
            return True
        # most saturated uncoloured vertex, ties by degree
        v = -1
        key = -1
        for u in range(n):
            if color[u] < 0:
                kk = sat[u] * 64 + deg[u]
                if kk > key:
                    key = kk
                    v = u
        avail = full & ~nmask[v]
        # symmetry breaking: at most one brand-new colour (the lowest unused)
        if used < k:
            avail &= (1 << (used + 1)) - 1
        nb = adj[v]
        while avail:
            lsb = avail & -avail
            c = lsb.bit_length() - 1
            avail ^= lsb
            color[v] = c
            changed = []
            ok = True
            m = nb
            while m:
                bl = m & -m
                u = bl.bit_length() - 1
                m ^= bl
                if color[u] < 0 and not nmask[u] & lsb:
                    nmask[u] |= lsb
                    sat[u] += 1
                    changed.append(u)
                    if nmask[u] == full:
                        ok = False
            if ok and search(colored + 1, used + (c == used)):
                return True
            for u in changed:
                nmask[u] &= ~lsb
                sat[u] -= 1
            color[v] = -1
        return False

    return search(0, 0)


def component_chi(adj, verts):
    """Exact chromatic number of one connected component (vertex list)."""
    n = len(verts)
    if n == 1:
        return 1
    idx = {v: i for i, v in enumerate(verts)}
    sub = [0] * n
    for v in verts:
        m = 0
        nb = adj[v]
        while nb:
            lsb = nb & -nb
            u = lsb.bit_length() - 1
            if u in idx:
                m |= 1 << idx[u]
            nb ^= lsb
        sub[idx[v]] = m
    deg = [bin(a).count("1") for a in sub]
    if max(deg) == 0:
        return 1
    ub = dsatur_greedy(sub, deg, n)
    lb = greedy_clique(sub, deg, n)
    if lb >= ub:
        return ub
    for k in range(lb, ub):
        if k_colorable(sub, deg, n, k):
            return k
    return ub


def chromatic_number(n, edges):
    if n == 0:
        return 0
    adj = [0] * n
    for u, v in edges:
        if u != v and 0 <= u < n and 0 <= v < n:
            adj[u] |= 1 << v
            adj[v] |= 1 << u
    seen = [False] * n
    chi = 1
    for s in range(n):
        if seen[s]:
            continue
        # BFS one component
        comp = []
        stack = [s]
        seen[s] = True
        while stack:
            v = stack.pop()
            comp.append(v)
            nb = adj[v]
            while nb:
                lsb = nb & -nb
                u = lsb.bit_length() - 1
                if not seen[u]:
                    seen[u] = True
                    stack.append(u)
                nb ^= lsb
        c = component_chi(adj, comp)
        if c > chi:
            chi = c
    return chi


def solve_text(text):
    it = iter(text.split())
    try:
        t = int(next(it))
    except StopIteration:
        return ""
    out = []
    for _ in range(t):
        try:
            n = int(next(it))
            m = int(next(it))
        except StopIteration:
            break
        edges = []
        for _ in range(m):
            try:
                u = int(next(it))
                v = int(next(it))
            except StopIteration:
                break
            edges.append((u, v))
        out.append(str(chromatic_number(n, edges)))
    return "\n".join(out) + ("\n" if out else "")


def main():
    in_dir = "/input"
    try:
        names = sorted(f for f in os.listdir(in_dir) if f.endswith(".in"))
    except OSError:
        names = []
    if names:
        os.makedirs("/output", exist_ok=True)
        for name in names:
            with open(os.path.join(in_dir, name)) as fh:
                result = solve_text(fh.read())
            with open(os.path.join("/output", name[:-3] + ".out"), "w") as fh:
                fh.write(result)
    else:
        sys.stdout.write(solve_text(sys.stdin.read()))


if __name__ == "__main__":
    main()
