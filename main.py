"""Set Cover Blitz: exact set cover, reduction first.

Reads the batch from /input/<id>.in and writes the answers to /output/<id>.out
(the make.fun grader's layout); with no /input it reads stdin and writes stdout.

The instance is shrunk before any search happens: duplicates and subset-
dominated subsets go, the elements split into independent groups that are
solved apart, and a subset that is the only holder of some element is taken
outright.  What is left is decided by asking, at a target that falls from the
greedy cover, "can this element set still be covered with at most k subsets?",
branching on the element with the fewest holders and recording in one table
both budgets already refuted and budgets already satisfied.  The lowest target
tried is the larger of a prefix sum of the biggest subsets and a count of
elements that no single subset of the group holds together.
"""

import os
import sys


def solve_instance(U, rows):
    full = (1 << U) - 1
    pairs = []
    seen = set()
    union = 0
    for row in rows:
        m = 0
        for e in row:
            m |= 1 << e
        if m and m not in seen:
            seen.add(m)
            pairs.append((m, row))
            union |= m
    if union != full:
        return -1

    pairs.sort(key=lambda ps: -ps[0].bit_count())
    kept = []
    for m, row in pairs:
        for t, _ in kept:
            if m & t == m:
                break
        else:
            kept.append((m, row))
    pairs = kept
    if pairs[0][0] == full:
        return 1

    holders = [None] * U
    for m, row in pairs:
        for e in row:
            lst = holders[e]
            if lst is None:
                holders[e] = [m]
            else:
                lst.append(m)

    root = list(range(U))

    def find(x):
        while root[x] != x:
            root[x] = root[root[x]]
            x = root[x]
        return x

    for m, row in pairs:
        base = find(row[0])
        for e in row[1:]:
            r = find(e)
            if r != base:
                root[r] = base

    groups = {}
    for m, row in pairs:
        groups.setdefault(find(row[0]), []).append(m)
    if len(groups) == 1:
        return solve_block([m for m, _ in pairs], full, holders, U)
    total = 0
    for masks in groups.values():
        block = 0
        for m in masks:
            block |= m
        total += solve_block(masks, block, holders, U)
    return total


def solve_block(masks, block, holders, U):
    taken = 0
    for e in range(U):
        if block >> e & 1 and len(holders[e]) == 1:
            block &= ~holders[e][0]
            taken += 1
    if block == 0:
        return taken

    sets = []
    for m in masks:
        t = m & block
        if t:
            sets.append(t)
    sizes = sorted((s.bit_count() for s in sets), reverse=True)
    nsets = len(sets)
    reach = [0] * (nsets + 1)
    acc = 0
    for i in range(nsets):
        acc += sizes[i]
        reach[i + 1] = acc

    need = block.bit_count()
    lower = -(-need // sizes[0])
    while lower <= nsets and reach[lower] < need:
        lower += 1

    rest = block
    upper = 0
    hint = set()
    while rest:
        best = 0
        pick = 0
        for s in sets:
            c = (s & rest).bit_count()
            if c > best:
                best = c
                pick = s
        hint.add(pick)
        rest &= ~pick
        upper += 1

    order = []
    for e in range(U):
        if block >> e & 1:
            order.append((len(holders[e]), 1 << e))
    order.sort()
    bits = [b for _, b in order]
    print_at = {}
    for bit in bits:
        # a block can hold the same restricted subset twice; one branch is enough
        options = tuple(dict.fromkeys(m & block for m in holders[bit.bit_length() - 1]
                                      if m & block))
        print_at[bit] = sorted(options, key=lambda x: (x not in hint, -x.bit_count()))

    # elements that no subset of this block holds together each need a
    # subset of their own, which no counting bound on sizes can see
    packed = 0
    covered = 0
    for bit in bits:
        if not bit & covered:
            packed += 1
            for s in print_at[bit]:
                covered |= s
    if packed > lower:
        lower = packed
    if lower >= upper:
        return taken + upper

    table = {}
    lookup = table.get

    def possible(mask, budget):
        # True when mask is covered by at most budget of the subsets
        v = lookup(mask)
        if v is not None:
            if v > 0:
                if v >= budget:
                    return False
            elif -v <= budget:
                return True
        if reach[budget] < mask.bit_count():
            return False
        for bit in bits:
            if mask & bit:
                options = print_at[bit]
                break
        if budget == 1:
            for s in options:
                if mask & ~s == 0:
                    if v is None or v > 1:
                        table[mask] = -1
                    return True
        else:
            left = budget - 1
            for s in options:
                nxt = mask & ~s
                if nxt == 0:
                    return True
                if possible(nxt, left):
                    if v is None or v > budget:
                        table[mask] = -budget
                    return True
        if v is None or v < budget:
            table[mask] = budget
        return False

    # ask at a target that falls from the greedy cover: the first target that
    # cannot be met leaves the previous answer, and the generous targets above
    # the optimum are answered in one descent, so the optimum is usually never
    # searched for
    for k in range(upper - 1, lower - 1, -1):
        if not possible(block, k):
            return taken + k + 1
    return taken + lower


def parse(data):
    vals = list(map(int, data.split()))
    pos = 0
    count = vals[pos]
    pos += 1
    cases = []
    for _ in range(count):
        U = vals[pos]
        M = vals[pos + 1]
        pos += 2
        rows = []
        for _ in range(M):
            k = vals[pos]
            pos += 1
            rows.append(vals[pos:pos + k])
            pos += k
        cases.append((U, rows))
    return cases


def main():
    data = None
    out_path = None
    try:
        names = os.listdir("/input")
    except OSError:
        names = []
    if names:
        name = names[0]
        with open(os.path.join("/input", name), "rb") as fh:
            data = fh.read()
        stem = name[:-3] if name.endswith(".in") else name
        out_path = os.path.join("/output", stem + ".out")
    if data is None:
        data = sys.stdin.buffer.read()
    text = "".join("%d\n" % solve_instance(U, rows) for U, rows in parse(data))
    if out_path is None:
        sys.stdout.write(text)
    else:
        with open(out_path, "w") as fh:
            fh.write(text)


if __name__ == "__main__":
    main()
