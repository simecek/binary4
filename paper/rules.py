#!/usr/bin/env python3
"""The rules of Section 4, as data, and a check that they do what the text says.

A rule reads: if all premises hold, then all statements of at least one
alternative hold.  Letters A, B, C, D stand for the four variables in any
order.  A CI structure breaks a rule if, for some assignment of variables to
letters, it contains the premises and contains none of the alternatives.

Run:  python3 paper/rules.py
Checks, against the frozen archive data, that
  * no positive binary type breaks any rule,
  * applied in order to the 1098 discrete types the rules leave
    369, 218, 178, 173, 172, 166, 159, 158, 156, 155 types,
  * the 155 survivors are exactly the positive binary types.
"""
import itertools
import json
from pathlib import Path

import diagrams as D

ARCHIVE = Path(__file__).resolve().parent.parent / "archived" / "paper" / "data"


def st(text):
    """'AB|CD' -> ('A', 'B', ('C', 'D'))  (letters; empty conditioning allowed)."""
    pair, _, cond = text.partition("|")
    return (pair[0], pair[1], tuple(cond))


def block(u, others):
    """Statements equivalent to: u is independent of the group `others`."""
    out = []
    for v in others:
        rest = [w for w in others if w != v]
        for r in range(len(rest) + 1):
            for K in itertools.combinations(rest, r):
                out.append((u, v, K))
    return out


def S(*texts):
    return [st(t) for t in texts]


# name, premises, alternatives
INTERSECTION = [
    ("intersection", S("AB|C", "AC|B"), [S("AB|", "AC|")]),
    ("intersection", S("AB|CD", "AC|BD"), [S("AB|D", "AC|D")]),
]
WEAK_TRANSITIVITY = [
    ("weak transitivity", S("AB|", "AB|C"), [S("AC|"), S("BC|")]),
]
_guards = [S("AD|C"), S("CD|A"), S("AC|", "AD|"), S("AC|", "CD|"),
           S("BD|C"), S("CD|B"), S("BC|", "BD|"), S("BC|", "CD|")]
GUARDED = [("guarded weak transitivity", S("AB|D", "AB|CD") + g, [S("AC|D"), S("BC|D")])
           for g in _guards]
TWO_MISSING = [("two missing edges", S("AB|D", "AB|CD", e), [S("AC|D"), S("BC|D")])
               for e in ("AC|BD", "AD|BC", "BC|AD", "BD|AC", "CD|AB")]
FOUR_SETS = [("four conditioning sets", S("AB|", "AB|C", "AB|D", "AB|CD"),
              [S("AC|BD"), S("AD|BC"), S("BC|AD"), S("BD|AC")])]
# four-cycle composition is stated for every triple U, V, W; the engine
# permutes A..D, so one representative per position of U relative to the
# fixed pairs AB, CD is enough -- we simply list all triples.
FOUR_CYCLE = [("four-cycle composition",
               S("AB|CD", "CD|AB") + [(u, v, ()), (u, w, ())],
               [block(u, [v, w])])
              for u in "ABCD" for v, w in itertools.combinations([x for x in "ABCD" if x != u], 2)]
THREE_MORE = [
    ("3-4", S("AB|CD", "AB|C", "AD|", "BD|"), [block("D", "AB"), S("CD|")]),
    ("4-1", S("AB|CD", "AB|", "BC|", "CD|", "AD|"), [block("D", "AC"), block("C", "BD")]),
    ("compatible means", S("AB|CD", "AD|B", "CD|B"), [block("C", "BD"), S("AB|C")]),
]
RESIDUAL = [("residual space", S("AB|CD", "AB|", "AC|", "AD|", "BC|", "BD|"),
             [block("A", "BCD"), block("B", "ACD")])]
SWITCHING = [("switching", S("AB|D", "AB|CD", "AC|B"), [S("AC|D"), S("BC|D"), S("BC|")])]
CYCLE = [("correlation cycle", S("AB|C", "AB|D", "AC|D", "BC|D"), [S("AD|"), S("BD|")])]

STAGES = [
    ("Intersection", INTERSECTION, 369),
    ("Weak transitivity", WEAK_TRANSITIVITY, 218),
    ("Guarded weak transitivity", GUARDED, 178),
    ("Two missing edges", TWO_MISSING, 173),
    ("Four conditioning sets", FOUR_SETS, 172),
    ("Four-cycle composition", FOUR_CYCLE, 166),
    ("Three further rules", THREE_MORE, 159),
    ("Residual space", RESIDUAL, 158),
    ("Switching", SWITCHING, 156),
    ("Correlation cycle", CYCLE, 155),
]


def instantiate(stmts, assign):
    m = 0
    for (a, b, K) in stmts:
        i, j = sorted((assign[a], assign[b]))
        m |= 1 << D.BIT[(i, j, tuple(sorted(assign[k] for k in K)))]
    return m


def compile_rules(rules):
    out = set()
    for _, prem, alts in rules:
        for perm in itertools.permutations(D.VARS):
            assign = dict(zip("ABCD", perm))
            out.add((instantiate(prem, assign),
                     tuple(sorted(instantiate(a, assign) for a in alts))))
    return out


def breaks(mask, compiled):
    return any(mask & p == p and all(mask & a != a for a in alts) for p, alts in compiled)


def intersection_or_copy(mask):
    """(ab|c), (ac|b)  =>  a _||_ bc,  or X_b and X_c are copies of each other.

    For copies, each of X_b, X_c is independent of everything given the
    other: eight statements must hold."""
    def has(i, j, K=()):
        i, j = sorted((i, j))
        return bool(mask >> D.BIT[(i, j, tuple(sorted(K)))] & 1)
    for a, b, c, d in itertools.permutations(D.VARS):
        if has(a, b, (c,)) and has(a, c, (b,)) and not (has(a, b) and has(a, c)):
            copy = all(has(x, y, K) for x, y, K in (
                (a, b, (c,)), (a, b, (c, d)), (a, c, (b,)), (a, c, (b, d)),
                (d, b, (c,)), (d, b, (c, a)), (d, c, (b,)), (d, c, (b, a))))
            if not copy:
                return False
    return True


def main():
    L = json.load(open(ARCHIVE / "catalogue_landscape.json"))["populations"]
    discrete = set(L["discrete"]["masks"])
    positive = set(L["positive_binary"]["masks"])
    binary = set(L["general_binary"]["masks"])
    assert len(discrete) == 1098 and len(positive) == 155 and positive <= binary <= discrete
    assert all(m == min(D.orbit(m)) for m in discrete)

    alive = set(discrete)
    for name, rules, expected in STAGES:
        c = compile_rules(rules)
        assert not any(breaks(m, c) for m in positive), name
        before = len(alive)
        alive = {m for m in alive if not breaks(m, c)}
        print(f"{name:28s} removes {before - len(alive):4d}  leaves {len(alive):4d}"
              f"   (archive: {expected})   binary types breaking it: "
              f"{sum(breaks(m, c) for m in binary)}")
    print("survivors equal the 155 positive binary types:", alive == positive)
    # rows 2, 5, 7, 8 and 10 hold with zeros; every other row is broken by a binary type
    rows = [INTERSECTION, WEAK_TRANSITIVITY, GUARDED, TWO_MISSING, FOUR_SETS, FOUR_CYCLE,
            *([r] for r in THREE_MORE), RESIDUAL, SWITCHING, CYCLE]
    holds = [n for n, rs in enumerate(rows, 1) if not any(breaks(m, compile_rules(rs)) for m in binary)]
    print("rows of Table 2 that no binary type breaks, zeros allowed:", holds)
    assert len(rows) == 12 and holds == [2, 5, 7, 8, 10]
    # ---- zero probabilities allowed (Section 5): the first two steps
    wt = compile_rules(WEAK_TRANSITIVITY)
    assert not any(breaks(m, wt) for m in binary)
    step1 = {m for m in discrete if not breaks(m, wt)}
    step2 = {m for m in step1 if intersection_or_copy(m)}
    assert binary <= step2
    print(f"zeros allowed: weak transitivity leaves {len(step1)} (archive: 741), "
          f"intersection-or-copy leaves {len(step2)} (archive: 512)")
    inter = compile_rules(INTERSECTION)
    print("zero-requiring types that break intersection:",
          sum(breaks(m, inter) for m in binary - positive), "of", len(binary - positive))


if __name__ == "__main__":
    main()
