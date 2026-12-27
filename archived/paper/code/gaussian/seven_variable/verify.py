"""Exact Gaussian certificate for the seven-variable binary obstruction.

Standard library only. The exclusion of ALL binary distributions is an
written proof in Section S6 of the supplement, not a solver result.
"""
from fractions import Fraction as F
from itertools import combinations
from pathlib import Path
import json

NAMES = ['A', 'B', 'C', 'D', 'E1', 'E2', 'E3']
SIGMA = [
    [17, 1, 3, 3, 3, 3, 3],
    [1, 17, 3, 3, 3, 3, 3],
    [3, 3, 17, 1, 3, 3, 3],
    [3, 3, 1, 17, 3, 3, 3],
    [3, 3, 3, 3, 3, 1, 1],
    [3, 3, 3, 3, 1, 3, 1],
    [3, 3, 3, 3, 1, 1, 3],
]


def det(matrix):
    a = [list(map(F, row)) for row in matrix]
    answer = F(1)
    for k in range(len(a)):
        pivot_row = next((r for r in range(k, len(a)) if a[r][k]), None)
        if pivot_row is None:
            return F(0)
        if pivot_row != k:
            a[k], a[pivot_row] = a[pivot_row], a[k]
            answer = -answer
        pivot = a[k][k]
        answer *= pivot
        for r in range(k + 1, len(a)):
            factor = a[r][k] / pivot
            for c in range(k + 1, len(a)):
                a[r][c] -= factor * a[k][c]
    return answer


def minor(i, j, conditioning):
    rows = [i] + sorted(conditioning)
    columns = [j] + sorted(conditioning)
    return det([[SIGMA[r][c] for c in columns] for r in rows])


def subsets(items):
    for size in range(len(items) + 1):
        yield from combinations(items, size)


def main():
    leading = [det([row[:k] for row in SIGMA[:k]]) for k in range(1, 8)]
    assert leading == [17, 288, 4608, 73728, 110592, 147456, 147456]
    assert all(x > 0 for x in leading)

    checks = []
    for i, j in combinations(range(7), 2):
        for conditioning in subsets([k for k in range(7) if k not in (i, j)]):
            value = minor(i, j, conditioning)
            checks.append(dict(i=NAMES[i], j=NAMES[j],
                               conditioning=[NAMES[k] for k in conditioning],
                               almost_principal_minor=str(value), holds=value == 0))
    assert len(checks) == 672

    # Each block separation is certified by all elementary consequences.
    for e in (4, 5, 6):
        for i in (0, 1):
            for j in (2, 3):
                for extra in subsets([k for k in range(4) if k not in (i, j)]):
                    assert minor(i, j, (e,) + extra) == 0

    # Conditional mutual independence of E1,E2,E3: include statements
    # conditioned also on the remaining E, avoiding any assumption of
    # composition for a hypothetical binary distribution.
    for base in ((0, 1), (2, 3)):
        for i, j in combinations((4, 5, 6), 2):
            for extra in subsets([k for k in (4, 5, 6) if k not in (i, j)]):
                assert minor(i, j, base + extra) == 0

    leaf_cis = []
    for i, j in combinations(range(4), 2):
        for conditioning in subsets([k for k in range(4) if k not in (i, j)]):
            if minor(i, j, conditioning) == 0:
                leaf_cis.append((i, j, conditioning))
    assert leaf_cis == [(0, 1, (2, 3)), (2, 3, (0, 1))]

    result = dict(
        variables=NAMES, covariance=SIGMA,
        leading_principal_minors=list(map(str, leading)),
        positive_definite=True,
        elementary_statements_checked=len(checks),
        true_elementary_statements=sum(c['holds'] for c in checks),
        proof_premises_verified=True,
        marginal_ABCD_has_exactly_two_elementary_CIs=True,
        binary_exclusion='Written proof in Section S6 of the supplement; no solver assumption.',
        checks=checks,
    )
    Path(__file__).with_name('certificate.json').write_text(json.dumps(result, indent=2) + '\n')
    print('Positive definite: exact leading minors', leading)
    print('All 672 Gaussian elementary CI statements evaluated.')
    print('True elementary statements:', result['true_elementary_statements'])
    print('All proof premises and all 22 omitted leaf CIs verified exactly.')


if __name__ == '__main__':
    main()
