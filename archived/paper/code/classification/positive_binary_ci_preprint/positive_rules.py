"""Proved necessary rules for strictly positive four-binary CI structures.

The rules used by audit_classification.py are rows 3-6 of Table 2 of the paper.
"""
import itertools as it
import json
from catalogue import ROOT, N, bit, labels

PERM4=list(it.permutations(N))
def fullbit(i,j):return bit(i,j,15^((1<<i)|(1<<j)))
def nfull(m):return sum(bool(m&fullbit(i,j)) for i,j in it.combinations(N,2))

def stable(m,a,b,c):
    """Sufficient conditions that a _||_ b | c=value holds at both values or neither."""
    return bool(m&bit(a,c,1<<b) or m&bit(b,c,1<<a)
                or (m&bit(a,b) and (m&bit(a,c) or m&bit(b,c))))

def stable_context_wt(m):
    for i,j,k,l in PERM4:
        if m&bit(i,j,1<<l) and m&fullbit(i,j):
            if stable(m,i,k,l) or stable(m,j,k,l):
                if not(m&bit(i,k,1<<l) or m&bit(j,k,1<<l)):
                    return {'i':i+1,'j':j+1,'k':k+1,'l':l+1}
    return None

def sparse_graph_wt(m):
    if nfull(m)<2:return None
    for i,j,k,l in PERM4:
        if m&bit(i,j,1<<l) and m&fullbit(i,j):
            if not(m&bit(i,k,1<<l) or m&bit(j,k,1<<l)):
                return {'i':i+1,'j':j+1,'k':k+1,'l':l+1}
    return None

def all_four_conditionings(m):
    for i,j in it.combinations(N,2):
        k,l=[a for a in N if a not in (i,j)]
        if all(m&bit(i,j,c) for c in (0,1<<k,1<<l,(1<<k)|(1<<l))):
            if not any(m&fullbit(a,b) for a,b in ((i,k),(i,l),(j,k),(j,l))):
                return {'i':i+1,'j':j+1,'k':k+1,'l':l+1}
    return None

def four_cycle_composition(m):
    opposite=next(((i,j,k,l) for i,j,k,l in PERM4
                   if m&fullbit(i,j) and m&fullbit(k,l)),None)
    if opposite is None:return None
    for a,b,c in it.permutations(N,3):
        if m&bit(a,b) and m&bit(a,c):
            if not(m&bit(a,b,1<<c) and m&bit(a,c,1<<b)):
                return {'opposite_missing_edges':[x+1 for x in opposite],
                        'a':a+1,'b':b+1,'c':c+1}
    return None

def block_ci(m,a,S):
    C=0
    for b in sorted(S):
        if not m&bit(a,b,C):return False
        C|=1<<b
    return True

def logistic_orthogonality(m):
    for a in N:
        others=[b for b in N if b!=a]
        cliques=[]
        for mask in range(1,16):
            if mask>>a&1:continue
            S=[b for b in others if mask>>b&1]
            if all(not m&fullbit(i,j) for i,j in it.combinations([a]+S,2)):
                cliques.append(S)
        if all(block_ci(m,a,S) for S in cliques) and not block_ci(m,a,others):
            return {'a':a+1,'clique_neighbors':[[x+1 for x in s] for s in cliques]}
    return None

RULES=[('stable_context_wt',stable_context_wt),
       ('sparse_graph_wt',sparse_graph_wt),
       ('all_four_conditionings',all_four_conditionings),
       ('four_cycle_composition',four_cycle_composition),
       ('logistic_orthogonality',logistic_orthogonality)]

