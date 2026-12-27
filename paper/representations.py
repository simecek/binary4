#!/usr/bin/env python3
"""Checks and tables for Sections 6-8 and Appendix B of main.tex.

Run:  python3 paper/representations.py
Everything is exact rational arithmetic.  The script
  * re-verifies one table for each of the 275 types and writes Appendix B,
  * checks the Gaussian examples of Section 6,
  * checks the five- and seven-variable examples of Section 7,
  * recomputes the lower bound for positive discrete types of Section 8.
"""
import csv
import itertools
import json
from fractions import Fraction as F
from pathlib import Path

import diagrams as D

ARCH = Path(__file__).resolve().parent.parent / "archived" / "paper"


# ------------------------------------------------------------ n variables
def det(M):
    M = [row[:] for row in M]
    n, d = len(M), F(1)
    for c in range(n):
        piv = next((r for r in range(c, n) if M[r][c] != 0), None)
        if piv is None:
            return F(0)
        if piv != c:
            M[c], M[piv] = M[piv], M[c]
            d = -d
        d *= M[c][c]
        for r in range(c + 1, n):
            f = M[r][c] / M[c][c]
            for k in range(c, n):
                M[r][k] -= f * M[c][k]
    return d


def statements(n):
    out = []
    for i, j in itertools.combinations(range(1, n + 1), 2):
        rest = [v for v in range(1, n + 1) if v not in (i, j)]
        for r in range(len(rest) + 1):
            for K in itertools.combinations(rest, r):
                out.append((i, j, K))
    return out


def gaussian_ci(S):
    """CI structure of a regular Gaussian with covariance matrix S."""
    n = len(S)
    assert all(det([[S[a][b] for b in range(k)] for a in range(k)]) > 0 for k in range(1, n + 1))
    out = set()
    for (i, j, K) in statements(n):
        rows, cols = [i] + list(K), [j] + list(K)
        if det([[F(S[a - 1][b - 1]) for b in cols] for a in rows]) == 0:
            out.add((i, j, K))
    return out


def binary_ci(w, n):
    """CI structure of a table w[(x1..xn)] of nonnegative weights."""
    out = set()
    for (i, j, K) in statements(n):
        ok = True
        for ctx in itertools.product((0, 1), repeat=len(K)):
            q = [[F(0), F(0)], [F(0), F(0)]]
            for x, v in w.items():
                if v and all(x[k - 1] == c for k, c in zip(K, ctx)):
                    q[x[i - 1]][x[j - 1]] += v
            if q[0][0] * q[1][1] != q[0][1] * q[1][0]:
                ok = False
                break
        if ok:
            out.add((i, j, K))
    return out


def table(weights, n=4):
    return {x: F(v) for x, v in zip(itertools.product((0, 1), repeat=n), weights)}


def frac_matrix(rows):
    return [[F(x) for x in r] for r in rows]


def lab(S):
    return " ".join(D.label(s) for s in sorted(S, key=lambda s: (len(s[2]), s)))


# ------------------------------------------------------------- Appendix B
def write_csv(rows):
    """Appendices A and B as one data file, one row per type."""
    data = D.HERE / "data"
    with open(data / "type_numbers.csv", newline="") as f:
        info = {int(r["number"]): r for r in csv.DictReader(f)}
    cells = ["w" + "".join(map(str, x)) for x in itertools.product((0, 1), repeat=4)]
    with open(data / "type_tables.csv", "w", newline="") as f:
        out = csv.writer(f, lineterminator="\n")
        out.writerow(["number", "kind", "statements"] + cells)
        for no, ws in rows:
            out.writerow([no, info[no]["kind"], info[no]["statements"]] + ws)


def appendix_tables(number):
    gauss = {t["canonical_mask"]: t["weights"] for t in json.load(open(
        ARCH / "code/gaussian/four_variable/gaussian_binary_ci4_rational_representations.json"))["types"]}
    pos = {t["canonical_mask"]: t["representation"] for t in json.load(open(
        ARCH / "data/positive_binary_ci4_representations.json"))["types"]}
    gen = {t["canonical_mask"]: t["representation"]["weights"] for t in json.load(open(
        ARCH / "data/general_binary_ci4_rational_representations.json"))["types"]}
    # the seven types whose archived positive tables are irrational
    new = {t["canonical_mask"]: t["weights"] for t in json.load(open(
        D.HERE / "data" / "positive_rational_tables.json"))["types"]}
    rows, used = [], 0
    for mask, no in sorted(number.items(), key=lambda kv: kv[1]):
        if mask in gauss:
            ws, want_positive = gauss[mask], True
        elif mask in pos and pos[mask]["encoding"] == "rational_weights":
            ws, want_positive = pos[mask]["weights"], True
        elif mask in pos:
            ws, want_positive = new[mask], True
            used += 1
        else:
            ws, want_positive = gen[mask], False
        w = table(ws)
        assert all(v.denominator == 1 for v in w.values())
        assert D.mask_of(D.ci_structure(w)) == mask, no
        assert (min(w.values()) > 0) == want_positive == (no <= 155), no
        rows.append((no, [int(v) for v in w.values()]))
    assert len(rows) == 275 and used == len(new) == 7
    write_csv(rows)
    print("Appendix B: 275 tables of whole numbers re-verified; all weights of types 1-155 are positive")

    def tex_rows(part):
        out = []
        for no, ws in part:
            if max(ws) >= 10000:
                out.append(f"{no} & \\multicolumn{{16}}{{@{{}}>{{\\raggedright\\arraybackslash}}p{{10.5cm}}@{{}}}}"
                           f"{{{', '.join('0' if v == 0 else str(v) for v in ws)}}} \\\\")
            else:
                out.append(f"{no} & " + " & ".join("$\\cdot$" if v == 0 else str(v) for v in ws) + " \\\\")
        return "\n".join(out)
    cells = ["".join(map(str, x)) for x in itertools.product((0, 1), repeat=4)]
    head = "Type & " + " & ".join(f"\\rotatebox{{90}}{{{c}}}" for c in cells) + " \\\\"
    body = ("\\begin{longtable}{@{}r" + "r" * 16 + "@{}}\n\\toprule\n" + head +
            "\n\\midrule\n\\endhead\n\\bottomrule\n\\endfoot\n" + tex_rows(rows) + "\n\\end{longtable}")
    D.write("appendix_tables.tex", body)


# ---------------------------------------------------------------- examples
def section6(number):
    def typ(S):
        return number[min(D.orbit(D.mask_of(S)))]
    # chain
    S = frac_matrix([[F(1, 2) ** abs(i - j) for j in range(4)] for i in range(4)])
    G = gaussian_ci(S)
    assert G == set(D.ci_structure(D.chain_table()))
    print("Gaussian chain, covariance (1/2)^|i-j|:", lab(G), "| type", typ(G))
    # precision matrix of the chain, times 3
    K3 = [[4, -2, 0, 0], [-2, 5, -2, 0], [0, -2, 5, -2], [0, 0, -2, 4]]
    prod = [[sum(S[i][k] * K3[k][j] for k in range(4)) for j in range(4)] for i in range(4)]
    assert prod == [[3 * (i == j) for j in range(4)] for i in range(4)]
    # rational product formula on the chain
    w = {}
    for x in itertools.product((0, 1), repeat=4):
        s = [2 * v - 1 for v in x]
        v = F(1)
        for i in range(4):
            for j in range(i + 1, 4):
                v *= 1 - F(K3[i][j], K3[i][i] + K3[j][j]) * s[i] * s[j]
        w[x] = v
    assert binary_ci(w, 4) == G and min(w.values()) > 0
    # correlation matching
    R = frac_matrix([[1, "1/4", 0, 0], ["1/4", 1, "1/4", 0], [0, "1/4", 1, 0], [0, 0, 0, 1]])
    G2 = gaussian_ci(R)
    w = {}
    for x in itertools.product((0, 1), repeat=4):
        s = [2 * v - 1 for v in x]
        w[x] = 1 + F(1, 4) * s[0] * s[1] + F(1, 4) * s[1] * s[2]
    assert binary_ci(w, 4) == G2 and min(w.values()) > 0
    print("correlation example:", len(G2), "statements | type", typ(G2),
          "| contains (13|):", (1, 3, ()) in G2, "| smallest cell", min(w.values()) / 16)
    D.write("corr_diagram.tex", D.diagram(D.mask_of(G2), size=1.6, labels=True, lw=0.6))
    # the type without a symmetric table
    R = frac_matrix([[1, "1/10", "3/40", 0], ["1/10", 1, "3/4", "2/9"],
                     ["3/40", "3/4", 1, "3/4"], [0, "2/9", "3/4", 1]])
    G3 = gaussian_ci(R)
    w = table([9, 9, 3, 3, 1, 9, 27, 3, 54, 6, 2, 18, 6, 6, 18, 18])
    assert binary_ci(w, 4) == G3 == {(1, 2, (3, 4)), (1, 3, (2,)), (1, 4, ())}
    print("type without a symmetric table:", lab(G3), "| type", typ(G3), "| sum", sum(w.values()))
    D.write("asym_diagram.tex", D.diagram(D.mask_of(G3), size=1.6, labels=True, lw=0.6))
    D.write("asym_table.tex", D.weight_table({x: v for x, v in w.items()}))


def product_formula(K):
    """The rational weights of Recipe 1 for the precision matrix K."""
    w = {}
    for x in itertools.product((0, 1), repeat=4):
        s = [2 * v - 1 for v in x]
        w[x] = F(1)
        for i, j in itertools.combinations(range(4), 2):
            w[x] *= 1 - K[i][j] / (K[i][i] + K[j][j]) * s[i] * s[j]
    return w


def exponential_ci(K):
    """CI structure of the weights exp(-x'Kx/2), x in {-1,1}^4, for rational K.

    A determinant is a sum of terms c*exp(q) with rational q.  Because e is
    transcendental, it vanishes only if the coefficients of all powers do."""
    q = {}
    for x in itertools.product((0, 1), repeat=4):
        s = [2 * v - 1 for v in x]
        q[x] = -sum(K[i][j] * s[i] * s[j] for i, j in itertools.combinations(range(4), 2))
    out = set()
    for (i, j, C) in statements(4):
        ok = True
        for ctx in itertools.product((0, 1), repeat=len(C)):
            cells = [x for x in q if all(x[k - 1] == c for k, c in zip(C, ctx))]
            coeff = {}
            for x in cells:
                for y in cells:
                    if x[i - 1] == 0 and y[i - 1] == 1 and x[j - 1] != y[j - 1]:
                        e = q[x] + q[y]
                        coeff[e] = coeff.get(e, 0) + (1 if x[j - 1] == 0 else -1)
            ok = ok and not any(coeff.values())
        if ok:
            out.add((i, j, C))
    return out


def recipe_coverage(number):
    """Which regular Gaussian types the two recipes of Section 6 reach."""
    pairs = list(itertools.combinations(range(4), 2))
    # Recipe 1: one precision matrix for each graph on four labelled vertices
    reached = set()
    for bits in range(64):
        K = [[F(5) if i == j else F(0) for j in range(4)] for i in range(4)]
        for b, (i, j) in enumerate(pairs):
            if bits >> b & 1:
                K[i][j] = K[j][i] = F(-1)
        G = gaussian_ci(inverse(K))
        w = product_formula(K)
        assert min(w.values()) > 0 and binary_ci(w, 4) == G
        reached.add(number[min(D.orbit(D.mask_of(G)))])
    assert sorted(reached) == [1, 4, 16, 35, 44, 47, 48, 50, 51, 52, 53]
    print("Theorem 4 covers", len(reached), "types:", sorted(reached))
    # both formulas outside Theorem 4: type 37 works, Example 7 does not
    Q37 = frac_matrix([[3, 1, 1, 0], [1, 3, 0, 1], [1, 0, 3, -1], [0, 1, -1, 3]])
    R7 = frac_matrix([[1, "1/4", 0, 0], ["1/4", 1, "1/4", 0], [0, "1/4", 1, 0], [0, 0, 0, 1]])
    for K, works in ((Q37, True), (inverse(R7), False)):
        G = gaussian_ci(inverse(K))
        assert (binary_ci(product_formula(K), 4) == G) == works
        assert (exponential_ci(K) == G) == works
        print("both formulas of Recipe 1", "work" if works else "fail", "for the example of type",
              number[min(D.orbit(D.mask_of(G)))])
    # Recipe 2: the archived correlation matrices, one for each of 52 types
    sym = json.load(open(ARCH / "data/symmetric_gaussian_representatives.json"))
    reached = set()
    for e in sym["types"]:
        Rm = frac_matrix(e["correlation_matrix"])
        t = F(e["t"])
        G = gaussian_ci(Rm)
        w = {}
        for x in itertools.product((0, 1), repeat=4):
            s = [2 * v - 1 for v in x]
            w[x] = (1 + sum(Rm[i][j] * s[i] * s[j] for i, j in pairs)
                    + t * s[0] * s[1] * s[2] * s[3])
        assert min(w.values()) > 0 and binary_ci(w, 4) == G
        for (i, j, K) in G:
            if len(K) == 2:
                k, l = K
                r = lambda a, b: Rm[a - 1][b - 1]
                assert t == r(i, k) * r(j, l) + r(i, l) * r(j, k) - r(i, j) * r(k, l)
        reached.add(number[min(D.orbit(D.mask_of(G)))])
    assert sorted(set(range(1, 54)) - reached) == [17]
    print("Recipe 2 reaches", len(reached), "types; the missing one is type 17")


def section7():
    S5 = frac_matrix([[7, 1, 2, 2, 2], [1, 7, 2, 2, 2], [2, 2, 7, 1, 2], [2, 2, 1, 7, 2], [2, 2, 2, 2, 2]])
    G = gaussian_ci(S5)
    w = {x: F(0) for x in itertools.product((0, 1), repeat=5)}
    for cell, v in {"00000": 2, "01000": 2, "10000": 2, "11000": 1,
                    "11001": 1, "11011": 2, "11101": 2, "11111": 2}.items():
        w[tuple(int(c) for c in cell)] = F(v)
    Bn = binary_ci(w, 5)
    expected = {(1, 2, (3, 4)), (3, 4, (1, 2))}
    for x in (1, 2):
        for y in (3, 4):
            rest = [v for v in (1, 2, 3, 4) if v not in (x, y)]
            for r in range(3):
                for K in itertools.combinations(rest, r):
                    expected.add((x, y, tuple(sorted(K + (5,)))))
    assert G == Bn == expected and len(G) == 18
    assert all(S5[i][j] != 0 for i in range(4) for j in range(4))
    print("five variables: Gaussian and 8-cell binary table agree on all 80 statements;",
          len(G), "hold")
    # Table S3 of the supplement: Gaussian determinant, largest binary determinant
    expected_rows = {
        (1, 2, ()): (1, 12), (1, 2, (3,)): (3, 4), (1, 2, (3, 4)): (0, 0), (1, 2, (5,)): (-2, 2),
        (1, 2, (3, 5)): (-10, 2), (1, 2, (3, 4, 5)): (-48, 2),
        (1, 3, ()): (2, 16), (1, 3, (2,)): (12, 8), (1, 3, (2, 4)): (72, 4), (1, 3, (5,)): (0, 0),
        (1, 3, (2, 5)): (0, 0), (1, 3, (2, 4, 5)): (0, 0),
        (1, 5, ()): (2, 28), (1, 5, (2,)): (12, 14), (1, 5, (3,)): (10, 12), (1, 5, (2, 3)): (60, 6),
        (1, 5, (3, 4)): (48, 4), (1, 5, (2, 3, 4)): (288, 2)}
    for (i, j, K), (gd, bd) in expected_rows.items():
        rows_, cols_ = [i] + list(K), [j] + list(K)
        assert det([[S5[a - 1][b - 1] for b in cols_] for a in rows_]) == gd, (i, j, K)
        best = 0
        for ctx in itertools.product((0, 1), repeat=len(K)):
            q = [[F(0), F(0)], [F(0), F(0)]]
            for x, v in w.items():
                if v and all(x[k - 1] == c for k, c in zip(K, ctx)):
                    q[x[i - 1]][x[j - 1]] += v
            best = max(best, abs(q[0][0] * q[1][1] - q[0][1] * q[1][0]))
        assert best == bd, (i, j, K, best)
    print("five variables: the 18 rows of Table S3 of the supplement are confirmed")
    for e in (0, 1):
        D.write(f"five_slice{e}.tex", D.support_grid(
            {x[:4]: str(v) for x, v in w.items() if v and x[4] == e}))
    margin = {}
    for x, v in w.items():
        margin[x[:4]] = margin.get(x[:4], 0) + v
    D.write("five_margin.tex", D.support_grid({x: str(v) for x, v in margin.items() if v}))

    S7 = frac_matrix([[17, 1, 3, 3, 3, 3, 3], [1, 17, 3, 3, 3, 3, 3], [3, 3, 17, 1, 3, 3, 3],
                      [3, 3, 1, 17, 3, 3, 3], [3, 3, 3, 3, 3, 1, 1], [3, 3, 3, 3, 1, 3, 1],
                      [3, 3, 3, 3, 1, 1, 3]])
    G7 = gaussian_ci(S7)
    four = {s for s in G7 if set(s[:2]) | set(s[2]) <= {1, 2, 3, 4}}
    assert four == {(1, 2, (3, 4)), (3, 4, (1, 2))}

    def condcov(i, j, K):
        rows_, cols_ = [i] + list(K), [j] + list(K)
        num = det([[S7[a - 1][b - 1] for b in cols_] for a in rows_])
        return num / det([[S7[a - 1][b - 1] for b in K] for a in K]) if K else num
    assert [condcov(1, 2, ()), condcov(1, 2, (3,)), condcov(1, 2, (3, 4)), condcov(1, 3, ()),
            condcov(1, 3, (2,)), condcov(1, 3, (2, 4))] == [1, F(8, 17), 0, 3, F(48, 17), F(96, 35)]
    for e in (5, 6, 7):                      # each of X5, X6, X7 separates {1,2} from {3,4}
        for x in (1, 2):
            for y in (3, 4):
                for K in ((), tuple(v for v in (1, 2) if v != x), tuple(v for v in (3, 4) if v != y),
                          tuple(sorted(v for v in (1, 2, 3, 4) if v not in (x, y)))):
                    assert (x, y, tuple(sorted(K + (e,)))) in G7
    for Z in ((1, 2), (3, 4)):               # X5, X6, X7 mutually independent given Z
        for a, b in ((5, 6), (5, 7), (6, 7)):
            c = ({5, 6, 7} - {a, b}).pop()
            assert (a, b, Z) in G7 and (a, b, tuple(sorted(Z + (c,)))) in G7
    print("seven variables: covariance matrix is positive definite;", len(G7), "of",
          len(statements(7)), "statements hold; the ones used in the proof are present")


def section8():
    L = json.load(open(ARCH / "data/catalogue_landscape.json"))["populations"]
    structures = set()
    for m in L["positive_binary"]["masks"]:
        structures |= D.orbit(m)
    assert len(structures) == 2045
    closed, frontier = set(structures), set(structures)
    while frontier:
        new = {a & b for a in frontier for b in structures} - closed
        closed |= new
        frontier = new
    types = {min(D.orbit(m)) for m in closed}
    print("intersections of positive binary structures:", len(closed), "structures,",
          len(types), "types")
    assert (len(closed), len(types)) == (4901, 315)
    assert types <= set(L["discrete"]["masks"])


def inverse(M):
    n = len(M)
    A = [row[:] + [F(int(i == j)) for j in range(n)] for i, row in enumerate(M)]
    for c in range(n):
        piv = next(r for r in range(c, n) if A[r][c] != 0)
        A[c], A[piv] = A[piv], A[c]
        A[c] = [v / A[c][c] for v in A[c]]
        for r in range(n):
            if r != c and A[r][c] != 0:
                A[r] = [a - A[r][c] * b for a, b in zip(A[r], A[c])]
    return [row[n:] for row in A]


def bridge_formulas(trials=20, n=3):
    """The two conditional-covariance formulas for the Gaussian bridge
    (Section S8 of the supplement), on random rational examples."""
    import random
    rng = random.Random(2026)

    def cc(S, i, j, K):
        if not K:
            return S[i][j]
        SK = inverse([[S[a][b] for b in K] for a in K])
        return S[i][j] - sum(S[i][a] * SK[x][y] * S[b][j]
                             for x, a in enumerate(K) for y, b in enumerate(K))
    checks = 0
    for _ in range(trials):
        blocks = []
        for _ in range(2):
            G = [[F(rng.randint(-3, 3)) for _ in range(n)] for _ in range(n)]
            blocks.append([[sum(G[i][k] * G[j][k] for k in range(n)) + (2 if i == j else 0)
                            for j in range(n)] for i in range(n)])
        A, B = blocks
        s = t = 0
        lam = F(1, rng.randint(40, 90))
        N = 2 * n
        S = [[A[i][j] if i < n and j < n else B[i - n][j - n] if i >= n and j >= n
              else lam * (A[i][s] * B[t][j - n] if i < n else A[j][s] * B[t][i - n])
              for j in range(N)] for i in range(N)]
        assert all(det([r[:k] for r in S[:k]]) > 0 for k in range(1, N + 1))
        for KU in [(), (1,), (2,), (1, 2), (0,), (0, 1)]:
            for KV in [(), (1,), (2,), (1, 2), (0,)]:
                K = list(KU) + [n + v for v in KV]
                cU = A[s][s] - cc(A, s, s, list(KU))
                cV = B[t][t] - cc(B, t, t, list(KV))
                den = 1 - lam ** 2 * cU * cV
                for i in range(n):
                    if i in KU:
                        continue
                    for j in range(n):
                        if j not in KV:
                            assert cc(S, i, n + j, K) == lam * cc(A, i, s, list(KU)) * cc(B, t, j, list(KV)) / den
                            checks += 1
                    for j in range(i + 1, n):
                        if j not in KU:
                            assert cc(S, i, j, K) == cc(A, i, j, list(KU)) - lam ** 2 * cV * cc(
                                A, i, s, list(KU)) * cc(A, j, s, list(KU)) / den
                            checks += 1
    print("bridge: both covariance formulas confirmed on", checks, "random instances")


def main():
    rows = list(csv.DictReader(open(D.INDEX)))
    groups = [[], [], []]
    for r in rows:
        g = 0 if r["gaussian_representable"] == "True" else 1 if r["positive_representable"] == "True" else 2
        groups[g].append((int(r["n_elementary_cis"]), int(r["canonical_mask"])))
    number, n = {}, 0
    for g in groups:
        for _, mask in sorted(g):
            n += 1
            number[mask] = n
    appendix_tables(number)
    section6(number)
    recipe_coverage(number)
    section7()
    section8()
    bridge_formulas()


if __name__ == "__main__":
    main()
