#!/usr/bin/env python3
"""The third and fourth step of Section 5 (Supplement, Section S4), programmed
from the text of the Supplement.

Run:  python3 paper/supports.py        (about a minute)
It starts from the 512 types left by the first two steps and checks that
  * 417 types are positive binary or have an admissible support,
  * 337 types remain after the rules that need only part of the table to
    be positive,
  * the 62 remaining types that are not binary keep 475 supports in all, and
    these 475 (type, support) pairs are exactly the cases that the archived
    computation passed to the solver,
  * no binary type is lost on the way.
A support is a 16-bit number; bit n belongs to the cell x1x2x3x4 with
n = 8*x1 + 4*x2 + 2*x3 + x4.
"""
import itertools
import json

import diagrams as D
import rules as R

CELLS = list(itertools.product((0, 1), repeat=4))
PERMS = list(itertools.permutations(D.VARS))
ALL = (1 << 24) - 1


def bit(i, j, K=()):
    i, j = sorted((i, j))
    return 1 << D.BIT[(i, j, tuple(sorted(K)))]


def has(m, x):
    return m & x == x


def group(u, others):
    """All statements contained in: u is independent of the group `others`."""
    m = 0
    for v in others:
        rest = [x for x in others if x != v]
        for r in range(len(rest) + 1):
            for K in itertools.combinations(rest, r):
                m |= bit(u, v, K)
    return m


# the 54 tables: statement, and the cells behind each of the four entries
TABLES = []
for (i, j, K) in D.STATEMENTS:
    for ctx in itertools.product((0, 1), repeat=len(K)):
        q = [[], [], [], []]
        for n, c in enumerate(CELLS):
            if all(c[k - 1] == v for k, v in zip(K, ctx)):
                q[2 * c[i - 1] + c[j - 1]].append(n)
        TABLES.append(((i, j, K), q))
assert len(TABLES) == 54

_combos = {}


def combos(s, variables):
    """Combinations of values of the given variables that occur on support s."""
    key = (s, variables)
    if key not in _combos:
        _combos[key] = frozenset(tuple(c[v - 1] for v in variables)
                                 for n, c in enumerate(CELLS) if s >> n & 1)
    return _combos[key]


def all_occur(s, variables):
    return len(combos(s, variables)) == 2 ** len(variables)


def forced_and_possible(s):
    """F(S) and P(S) of the support test (Lemma 'the test with zeros')."""
    forced = possible = ALL
    for st, q in TABLES:
        pos = tuple(any(s >> n & 1 for n in cells) for cells in q)
        opposite = pos in ((True, False, False, True), (False, True, True, False))
        if sum(pos) == 3 or opposite:
            possible &= ~(1 << D.BIT[st])
        if sum(pos) == 4 or sum(pos) == 3 or opposite:
            forced &= ~(1 << D.BIT[st])
    return forced, possible


def never_tied(s, b, c, L):
    """Lemma 'intersection on a support': True if X_b and X_c are not tied in
    any case X_L = x_L that occurs."""
    for xl in combos(s, L):
        pairs = {(cell[b - 1], cell[c - 1]) for n, cell in enumerate(CELLS)
                 if s >> n & 1 and all(cell[v - 1] == x for v, x in zip(L, xl))}
        if pairs in ({(0, 0), (1, 1)}, {(0, 1), (1, 0)}):
            return False
    return True


def breaks_intersection(m, s, a, b, c, d):
    for L in ((), (d,)):
        if has(m, bit(a, b, (c,) + L) | bit(a, c, (b,) + L)) and never_tied(s, b, c, L):
            if not has(m, bit(a, b, L) | bit(a, c, L)):
                return True
    return False


def eight(b, c, a, d):
    """The eight statements that hold when X_c is a copy of X_b."""
    return (bit(a, b, (c,)) | bit(a, b, (c, d)) | bit(a, c, (b,)) | bit(a, c, (b, d)) |
            bit(d, b, (c,)) | bit(d, b, (c, a)) | bit(d, c, (b,)) | bit(d, c, (b, a)))


def breaks_fourth_step(m, s, a, b, c, d):
    """Does type m on support s break one of the rules of the fourth step?"""
    # guarded weak transitivity
    if has(m, bit(a, b, (d,)) | bit(a, b, (c, d))) and not (m & bit(a, c, (d,)) or m & bit(b, c, (d,))):
        if (has(m, bit(a, c) | bit(a, d)) or has(m, bit(a, c) | bit(c, d)) or
                has(m, bit(b, c) | bit(b, d)) or has(m, bit(b, c) | bit(c, d))):
            return True                                   # guards without requirement
        if ((m & bit(a, d, (c,)) and all_occur(s, (c, d))) or (m & bit(c, d, (a,)) and all_occur(s, (a, d))) or
                (m & bit(b, d, (c,)) and all_occur(s, (c, d))) or (m & bit(c, d, (b,)) and all_occur(s, (b, d)))):
            return True                                   # guards that need four combinations
        # row 11, needs all eight combinations of (b, c, d)
        if m & bit(a, c, (b,)) and not m & bit(b, c) and all_occur(s, (b, c, d)):
            return True
    # row 7
    if has(m, bit(a, b, (c, d)) | bit(a, b, (c,)) | bit(a, d) | bit(b, d)):
        if not (has(m, group(d, (a, b))) or m & bit(c, d)):
            return True
    # row 8
    if has(m, bit(a, b, (c, d)) | bit(a, b) | bit(b, c) | bit(c, d) | bit(a, d)):
        if not (has(m, group(d, (a, c))) or has(m, group(c, (b, d)))):
            return True
    # row 10
    if has(m, bit(a, b, (c, d)) | bit(a, b) | bit(a, c) | bit(a, d) | bit(b, c) | bit(b, d)):
        if not (has(m, group(a, (b, c, d))) or has(m, group(b, (a, c, d)))):
            return True
    # row 12 with the copy alternative
    if has(m, bit(a, b, (c,)) | bit(a, b, (d,)) | bit(a, c, (d,)) | bit(b, c, (d,))):
        if not (m & bit(a, d) or m & bit(b, d) or has(m, eight(c, d, a, b))):
            return True
    # row 9, needs all combinations of (b, d) and of (c, d)
    if has(m, bit(a, b, (c, d)) | bit(a, d, (b,)) | bit(c, d, (b,))):
        if all_occur(s, (b, d)) and all_occur(s, (c, d)):
            if not (has(m, group(c, (b, d))) or m & bit(a, b, (c,))):
                return True
    # a positive slice
    if has(m, bit(a, d, (b, c)) | bit(b, c, (a, d)) | bit(a, b) | bit(a, c)):
        if any(all(s >> n & 1 for n, cell in enumerate(CELLS) if cell[d - 1] == y) for y in (0, 1)):
            if not has(m, group(a, (b, c))):
                return True
    return False


def flip_orbit_min(s):
    return min(sum(1 << (n ^ f) for n in range(16) if s >> n & 1) for f in range(16))


def main():
    L = json.load(open(R.ARCHIVE / "catalogue_landscape.json"))["populations"]
    discrete = set(L["discrete"]["masks"])
    positive = set(L["positive_binary"]["masks"])
    binary = set(L["general_binary"]["masks"])
    wt = R.compile_rules(R.WEAK_TRANSITIVITY)
    step2 = sorted(m for m in discrete if not R.breaks(m, wt) and R.intersection_or_copy(m))
    assert len(step2) == 512

    supports = sorted({flip_orbit_min(s) for s in range(1, (1 << 16) - 1)})
    assert len(supports) == 4334
    fp = {s: forced_and_possible(s) for s in supports}

    admissible = {}
    for m in step2:
        admissible[m] = [s for s in supports
                         if not (fp[s][0] & ~m) and not (m & ~fp[s][1])
                         and not any(breaks_intersection(m, s, *p) for p in PERMS)]
    step3 = [m for m in step2 if m in positive or admissible[m]]
    print("third step:", len(step3), "types are positive binary or have an admissible support")
    assert len(step3) == 417

    left = {m: [s for s in admissible[m] if not any(breaks_fourth_step(m, s, *p) for p in PERMS)]
            for m in step3}
    step4 = [m for m in step3 if m in positive or left[m]]
    print("fourth step:", len(step4), "types remain")
    assert len(step4) == 337 and binary <= set(step4)

    rest = [m for m in step4 if m not in binary]
    pairs = {(m, s) for m in rest for s in left[m]}
    print("not binary:", len(rest), "types with", len(pairs), "supports in all")
    assert (len(rest), len(pairs)) == (62, 475)

    # row 5 also holds with zeros; it is not used above
    row5 = R.compile_rules(R.FOUR_SETS)
    by_hand = [m for m in rest if R.breaks(m, row5)]
    cases = sum(len(left[m]) for m in by_hand)
    print("row 5 would exclude", len(by_hand), "of these types, with", cases, "supports")
    assert (len(by_hand), cases) == (1, 27) and not any(R.breaks(m, row5) for m in binary)

    audit = json.load(open(R.ARCHIVE.parent / "code" / "classification" / "general_binary_ci4"
                           / "infeasibility_audit.json"))
    archived = {(c["mask"], flip_orbit_min(c["support"])) for c in audit["cases"]}
    assert all(c["status"] == "unsat" for c in audit["cases"]) and len(archived) == 475
    print("the 475 pairs are exactly the archived solver cases:", pairs == archived)
    assert pairs == archived


if __name__ == "__main__":
    main()
