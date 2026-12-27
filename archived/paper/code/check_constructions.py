"""Exact implementation checks for the matrix constructions in the paper.

Uses rational arithmetic and an independently implemented determinant formula.
The analytic theorems do not depend on these finite examples.
"""
from fractions import Fraction as F
from itertools import combinations, permutations, product
from functools import reduce
import json
import operator


def det(a):
    n = len(a)
    return sum((-1) ** sum(p[i] > p[j] for i in range(n) for j in range(i + 1, n))
               * reduce(operator.mul, (a[i][p[i]] for i in range(n)), F(1))
               for p in permutations(range(n)))


def inverse(a):
    n, d = len(a), det(a)
    return [[(-1) ** (i+j) * det([[a[r][c] for c in range(n) if c != i]
                                 for r in range(n) if r != j]) / d
             for j in range(n)] for i in range(n)]


STATES = list(product((-1, 1), repeat=4))
EDGES = list(combinations(range(4), 2))


def check(sigma, weights):
    assert min(weights) > 0
    assert all(det([row[:k] for row in sigma[:k]]) > 0 for k in range(1, 5))
    checked = 0
    for i, j in EDGES:
        for mask in range(16):
            if mask & ((1 << i) | (1 << j)):
                continue
            k = [v for v in range(4) if mask >> v & 1]
            gaussian = det([[sigma[r][c] for c in [j, *k]] for r in [i, *k]]) == 0
            determinants = []
            for ctx in product((-1, 1), repeat=len(k)):
                q = [[F(0), F(0)], [F(0), F(0)]]
                for x, w in zip(STATES, weights):
                    if all(x[v] == value for v, value in zip(k, ctx)):
                        q[(x[i]+1)//2][(x[j]+1)//2] += w
                determinants.append(q[0][0]*q[1][1]-q[0][1]*q[1][0])
            assert gaussian == all(d == 0 for d in determinants), (i, j, k)
            checked += 1
    return checked


def main():
    signed = fixed = 0
    signs = (1, -1, 1, -1)
    for graph in range(64):
        k = [[F(5 if i == j else 0) for j in range(4)] for i in range(4)]
        for e, (i, j) in enumerate(EDGES):
            if graph >> e & 1:
                k[i][j] = k[j][i] = F(-signs[i]*signs[j])
        sigma = inverse(k)
        w = [reduce(operator.mul,
                    (1-k[i][j]*x[i]*x[j]/(k[i][i]+k[j][j]) for i,j in EDGES), F(1))
             for x in STATES]
        signed += check(sigma, w)
        w = [F(2) ** sum(bool(graph >> e & 1) and x[i] == x[j]
                        for e, (i,j) in enumerate(EDGES)) for x in STATES]
        fixed += check(sigma, w)
    r = [[F(1), F(1,4), F(0), F(0)],
         [F(1,4), F(1), F(1,4), F(0)],
         [F(0), F(1,4), F(1), F(0)],
         [F(0), F(0), F(0), F(1)]]
    w = [(1+sum(r[i][j]*x[i]*x[j] for i,j in EDGES))/16 for x in STATES]
    symmetric = check(r, w)
    assert sum(w) == 1 and min(w) == F(1,32)
    print(json.dumps({"signed_precision_graphs": 64, "signed_precision_ci_checks": signed,
                      "fixed_graph_ci_checks": fixed, "symmetric_example_ci_checks": symmetric,
                      "all_exact_checks_passed": True}, indent=2))


if __name__ == '__main__':
    main()
