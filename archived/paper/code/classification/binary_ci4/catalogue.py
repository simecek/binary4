"""Reconstruct Studeny (2021) discrete CI catalogue and apply sound binary filters.

Only standard elementary CI statements are recorded; no functional dependencies.
States are in lexicographic order 0000,...,1111; variables are numbered 1,...,4
in output, and 0,...,3 internally. All probability calculations use integers.
"""
import itertools as it
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
N = range(4)
STATEMENTS = [(i,j,c) for i,j in it.combinations(N,2)
              for c in range(16) if not c & ((1<<i)|(1<<j))]
INDEX = {s:k for k,s in enumerate(STATEMENTS)}
FULL = (1<<24)-1
PERMS = list(it.permutations(N))
def bit(i,j,c=0): return 1<<INDEX[(min(i,j),max(i,j),c)]
def perm_mask(c,p): return sum(1<<p[k] for k in N if c>>k&1)
MAPS = [[INDEX[(min(p[i],p[j]),max(p[i],p[j]),perm_mask(c,p))]
         for i,j,c in STATEMENTS] for p in PERMS]
def transform(m, mp):
    return sum(1<<mp[k] for k in range(24) if m>>k&1)
def canonical(m): return min(transform(m,mp) for mp in MAPS)
def labels(m):
    return [f'{i+1}{j+1}|'+''.join(str(k+1) for k in N if c>>k&1)
            for n,(i,j,c) in enumerate(STATEMENTS) if m>>n&1]

def ci_of_distribution(rows):
    """rows: iterable of (state tuple, nonnegative integer weight), any alphabets."""
    rows = [(tuple(x),int(w)) for x,w in rows if w]
    result = 0
    for n,(i,j,c) in enumerate(STATEMENTS):
        tables = {}
        for x,w in rows:
            context = tuple(x[k] for k in N if c>>k&1)
            t = tables.setdefault(context,{})
            t[x[i],x[j]] = t.get((x[i],x[j]),0)+w
        good = True
        for t in tables.values():
            aa={a for a,b in t}; bb={b for a,b in t}
            rr={a:sum(v for (u,b),v in t.items() if u==a) for a in aa}
            cc={b:sum(v for (a,vb),v in t.items() if vb==b) for b in bb}
            total=sum(t.values())
            if any(t.get((a,b),0)*total != rr[a]*cc[b] for a in aa for b in bb):
                good=False;break
        if good: result |= 1<<n
    return result

def parse(rows):
    return [(tuple(map(int,s)),w) for s,w in rows]

def discrete_catalogue():
    # Studeny arXiv:2012.04092, Appendix B, I--IX and Section 4.2, Examples 1--4.
    examples = [
      [('0000',1),('1100',1)],
      [('0000',1),('1110',1)],
      [('0000',1),('1111',1)],
      [('0000',1),('0110',1),('1010',1),('1100',1)],
      [(f'{x:04b}',1) for x in range(16) if x.bit_count()%2==0],
      [('0000',1),('0011',1),('1101',1),('1110',1)],
      [('0000',1),('0111',1),('0222',1),('1012',1),('1120',1),('1201',1),('2021',1),('2102',1),('2210',1)],
      [('0000',1),('1011',1),('2101',1),('3110',1)],
      [('0000',1),('0011',1),('0102',1),('0113',1),('1003',1),('1012',1),('1101',1),('1110',1)],
      [('0000',1),('0101',1),('1001',1),('1111',1)],
      [('0000',2),('0110',2),('1001',2),('1100',1),('1110',1)],
      [('0001',2),('0011',1),('0111',1),('1001',1),('1011',1),('1110',1)],
      [('0000',2),('0100',1),('0110',1),('1000',1),('1001',1),('1100',1)],
    ]
    seeds={transform(ci_of_distribution(parse(e)),mp) for e in examples for mp in MAPS}
    assert len(seeds)==91, len(seeds)
    models={FULL}
    for m in sorted(seeds): models |= {n&m for n in models}
    assert len(models)==18478, len(models)
    types=sorted({canonical(m) for m in models})
    assert len(types)==1098, len(types)
    return models,types,examples

def weak_transitivity(m):
    # C is a SINGLE binary conditioning variable, with NO additional context.
    # i _||_ j and i _||_ j | k => i _||_ k OR j _||_ k.
    for i,j,k in it.permutations(N,3):
        if m&bit(i,j) and m&bit(i,j,1<<k):
            if not (m&bit(i,k) or m&bit(j,k)): return False
    return True

def agrees_with_equal_variables(m,j,k):
    # Necessary CI constraints if sigma(X_j)=sigma(X_k). This includes constants.
    # Substitute k -> j in each CI. Conditioned variables make the statement true;
    # identical remaining formal statements, including self-CI/FD, have equal truth.
    seen={}
    for n,(a,b,c) in enumerate(STATEMENTS):
        a=j if a==k else a; b=j if b==k else b
        cc=(c & ~(1<<k)) | ((1<<j) if c>>k&1 else 0)
        truth=bool(m>>n&1)
        if cc & ((1<<a)|(1<<b)):
            if not truth:return False
        else:
            key=(min(a,b),max(a,b),cc)
            if key in seen and seen[key]!=truth:return False
            seen[key]=truth
    return True

def binary_intersection(m):
    # Binary support-graph argument: i _||_ j|k and i _||_ k|j implies
    # i _||_ (j,k), OR sigma(X_j)=sigma(X_k). No extra conditioning here.
    for i,j,k in it.permutations(N,3):
        if m&bit(i,j,1<<k) and m&bit(i,k,1<<j):
            if not (m&bit(i,j) and m&bit(i,k)):
                if not agrees_with_equal_variables(m,j,k): return False
    return True

def intersection(m):
    # Strict positivity implies the standard intersection axiom, in every context.
    for i,j,k in it.permutations(N,3):
        rem = 15 ^ ((1<<i)|(1<<j)|(1<<k))
        for c in (0,rem):
            if m&bit(i,j,c|(1<<k)) and m&bit(i,k,c|(1<<j)):
                if not(m&bit(i,j,c) and m&bit(i,k,c)):return False
    return True

def main():
    models,types,examples=discrete_catalogue()
    weak=[m for m in types if weak_transitivity(m)]
    binary=[m for m in weak if binary_intersection(m)]
    positive=[m for m in binary if intersection(m)]
    stats={'discrete_labeled':len(models),'discrete_types':len(types),
      'after_binary_weak_transitivity':len(weak),
      'after_binary_intersection':len(binary),'positive_upper':len(positive)}
    print(json.dumps(stats,indent=2),flush=True)
    (ROOT/'candidates.json').write_text(json.dumps({'statistics':stats,
      'discrete_types':types,'binary_candidates':binary,'positive_candidates':positive},indent=2))
    # Seeds for the binary witness search. Nonbinary examples only generate the upper catalogue.
    states=list(it.product(range(2),repeat=4))
    binary_seeds=[]
    for e in examples:
        rows=dict(parse(e))
        if all(max(x)<2 for x in rows): binary_seeds.append([rows.get(x,0) for x in states])
    (ROOT/'seed_weights.json').write_text(json.dumps(binary_seeds))
    (ROOT/'statement_order.json').write_text(json.dumps([{'bit':n,'i':i+1,'j':j+1,
      'conditioning':[k+1 for k in N if c>>k&1]} for n,(i,j,c) in enumerate(STATEMENTS)],indent=2))

if __name__=='__main__':main()
