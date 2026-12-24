"""Exact minimum set cover, through feasibility questions asked at falling targets.

The instance is a universe of up to 40 elements and up to 64 subsets.  The
answer is the fewest subsets that hold every element, or -1 when an element is
in no subset.

Instead of minimising inside one search, this program asks a yes/no question:
can these elements still be covered with at most b subsets?  The count starts at
a greedy cover and falls by one each time the question answers yes, so the last
count that survives is the optimum.

  * Reduction first: duplicated and empty subsets go, a subset contained in
    another goes, an element implied by another element's subsets goes, and the
    subsets forced by an element held nowhere else are counted and removed.
    Independent components are solved one at a time and their counts added.
  * A question is a depth-first search on the uncovered bitmask.  A mask that
    failed at some budget fails at every smaller budget, so a table keeps the
    largest budget each mask failed at and the table is shared by all the
    questions asked of one component; the later, tighter questions reuse it.
  * Cheap cuts first: when the uncovered count fits in the budget the answer is
    yes at once (one subset per element); a packing of elements that no subset
    holds two of must fit in the budget; and the k biggest gains must reach the
    uncovered count for k subsets to be able to answer yes.
  * The search branches on the uncovered element that the fewest subsets hold,
    biggest subsets first, and a candidate another candidate contains is
    dropped, since the larger one is never worse.
"""

import os
import sys


def read_input():
    """The graders hand the batch over as /input/<id>.in; stdin is the fallback."""
    try:
        names = os.listdir('/input')
    except OSError:
        names = ()
    for name in names:
        if name.endswith('.in'):
            with open('/input/' + name, 'rb') as handle:
                return handle.read(), name[:-3]
    return sys.stdin.buffer.read(), None


def write_output(text, case_id):
    if case_id is None:
        sys.stdout.write(text)
        return
    with open('/output/' + case_id + '.out', 'w', encoding='utf-8') as handle:
        handle.write(text)


BP = int.bit_count


def maximal_sets(sets):
    """Drop empty masks and masks another mask contains."""
    kept = []
    for mask in sorted(set(sets), key=BP, reverse=True):
        if not mask:
            continue
        for other in kept:
            if mask & other == mask:
                break
        else:
            kept.append(mask)
    return kept


def greedy_cover(masks, full):
    chosen = []
    remaining = full
    while remaining:
        pick = 0
        score = 0
        for mask in masks:
            gain = (mask & remaining).bit_count()
            if gain > score:
                score = gain
                pick = mask
        remaining &= ~pick
        chosen.append(pick)
    counts = [0] * full.bit_length()
    for mask in chosen:
        probe = mask
        while probe:
            bit = probe & -probe
            counts[bit.bit_length() - 1] += 1
            probe ^= bit
    kept = 0
    for mask in chosen:
        probe = mask
        while probe:
            bit = probe & -probe
            if counts[bit.bit_length() - 1] < 2:
                kept += 1
                break
            probe ^= bit
        else:
            probe = mask
            while probe:
                bit = probe & -probe
                counts[bit.bit_length() - 1] -= 1
                probe ^= bit
    return kept


def split_components(elements, masks):
    """Groups of elements that share no subset, with the subsets of each."""
    index = {e: i for i, e in enumerate(elements)}
    parent = list(range(len(elements)))

    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a

    for mask in masks:
        probe = mask
        first = -1
        while probe:
            bit = probe & -probe
            e = index[bit.bit_length() - 1]
            if first < 0:
                first = e
            else:
                a, b = find(first), find(e)
                if a != b:
                    parent[a] = b
            probe ^= bit
    roots = {}
    for e in elements:
        roots.setdefault(find(index[e]), []).append(e)
    if len(roots) == 1:
        return [(elements, masks)]
    groups = list(roots.values())
    owner = {}
    for i, group in enumerate(groups):
        for e in group:
            owner[e] = i
    split = [[] for _ in groups]
    for mask in masks:
        split[owner[(mask & -mask).bit_length() - 1]].append(mask)
    return list(zip(groups, split))


def reduce_instance(sets, full):
    """Count the forced subsets and return the instance that is left."""
    forced_count = 0
    elements = [e for e in range(full.bit_length()) if full >> e & 1]
    masks = maximal_sets(sets)
    while masks and elements:
        coverers = {}
        for i, mask in enumerate(masks):
            probe = mask
            while probe:
                bit = probe & -probe
                e = bit.bit_length() - 1
                coverers[e] = coverers.get(e, 0) | (1 << i)
                probe ^= bit

        # the element whose subsets the other's subsets contain is implied
        implied = set()
        items = list(coverers.items())
        for x, cx in items:
            for y, cy in items:
                if y != x and cx & cy == cy and (cy != cx or y < x):
                    implied.add(x)
                    break
        if implied:
            elements = [e for e in elements if e not in implied]
            alive = set(elements)
            trimmed = []
            for mask in masks:
                m = 0
                probe = mask
                while probe:
                    bit = probe & -probe
                    if bit.bit_length() - 1 in alive:
                        m |= bit
                    probe ^= bit
                if m:
                    trimmed.append(m)
            masks = maximal_sets(trimmed)
            continue

        single = 0
        forced = None
        for e, ce in coverers.items():
            if ce & (ce - 1) == 0:
                single = ce
                forced = masks[ce.bit_length() - 1]
                break
        if forced is None:
            break

        forced_count += 1
        elements = [e for e in elements if not forced >> e & 1]
        alive = set(elements)
        trimmed = []
        for mask in masks:
            m = 0
            probe = mask & ~forced
            while probe:
                bit = probe & -probe
                if bit.bit_length() - 1 in alive:
                    m |= bit
                probe ^= bit
            if m:
                trimmed.append(m)
        masks = maximal_sets(trimmed)
    return forced_count, elements, masks


def cover_count(elements, masks, upper):
    """Fewest masks covering every element of this component."""
    universe = len(elements)
    index = {e: i for i, e in enumerate(elements)}
    reduced = []
    for mask in masks:
        m = 0
        probe = mask
        while probe:
            bit = probe & -probe
            i = index.get(bit.bit_length() - 1)
            if i is not None:
                m |= 1 << i
            probe ^= bit
        if m:
            reduced.append(m)
    masks = maximal_sets(reduced)
    full = (1 << universe) - 1
    if not full:
        return 0
    if full & (full - 1) == 0:
        return 1

    buckets = [[] for _ in range(universe)]
    for mask in masks:
        probe = mask
        while probe:
            bit = probe & -probe
            buckets[bit.bit_length() - 1].append(mask)
            probe ^= bit
    cand = [tuple(bucket) for bucket in buckets]
    order = sorted(range(universe), key=lambda e: len(cand[e]))
    bits = [1 << e for e in range(universe)]

    target = greedy_cover(masks, full)
    if target > upper:
        target = upper

    total = 0
    lower = 0
    for gain in sorted([(m & full).bit_count() for m in masks], reverse=True):
        total += gain
        lower += 1
        if total >= full.bit_count():
            break
    if lower >= target:
        return target

    # elements that no subset holds two of need one subset each
    conflicts = [0] * universe
    for mask in masks:
        probe = mask
        while probe:
            bit = probe & -probe
            conflicts[bit.bit_length() - 1] |= mask
            probe ^= bit
    pack_order = sorted(range(universe), key=lambda e: conflicts[e].bit_count())

    failed = {}
    get = failed.get

    def feasible(mask, budget):
        if not mask:
            return True
        if get(mask, -1) >= budget:
            return False
        need = mask.bit_count()
        if need <= budget:
            return True

        avail = mask
        packed = 0
        for element in pack_order:
            if avail & bits[element]:
                packed += 1
                if packed > budget:
                    failed[mask] = budget
                    return False
                avail &= ~conflicts[element]

        gains = sorted([(m & mask).bit_count() for m in masks], reverse=True)
        total = 0
        count = 0
        for gain in gains:
            total += gain
            count += 1
            if total >= need:
                break
        if count > budget:
            failed[mask] = budget
            return False

        for element in order:
            if mask & bits[element]:
                options = cand[element]
                break

        kept = []
        for mask2 in options:
            restricted = mask2 & mask
            for other in kept:
                if restricted & other == restricted:
                    break
            else:
                kept.append(restricted)

        for restricted in kept:
            rest = mask ^ restricted
            if not rest or feasible(rest, budget - 1):
                return True
        failed[mask] = budget
        return False

    while True:
        if not feasible(full, target - 1):
            return target
        target -= 1


def minimal_cover(sets, full):
    if full == 0:
        return 0
    covered = 0
    for mask in sets:
        covered |= mask
    if covered != full:
        return -1
    if full & (full - 1) == 0:
        return 1

    total, elements, masks = reduce_instance(maximal_sets(sets), full)
    if not elements:
        return total
    if not masks:
        return -1
    upper = len(masks) + 1
    for group, sub in split_components(elements, masks):
        total += cover_count(group, sub, upper)
    return total


def main():
    data, case_id = read_input()
    tokens = data.split()
    pos = 0
    cases = int(tokens[pos])
    pos += 1
    answers = []
    for _ in range(cases):
        universe = int(tokens[pos])
        count = int(tokens[pos + 1])
        pos += 2
        sets = []
        for _ in range(count):
            size = int(tokens[pos])
            pos += 1
            mask = 0
            for token in tokens[pos:pos + size]:
                mask |= 1 << int(token)
            pos += size
            sets.append(mask)
        answers.append(minimal_cover(sets, (1 << universe) - 1))
    write_output('\n'.join(map(str, answers)) + '\n', case_id)


main()
