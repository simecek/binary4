import sys,json,itertools as it
from pathlib import Path
ROOT=Path(__file__).resolve().parent
import z3
from ci_utils import STATEMENTS,INDEX,canonical,labels
b=z3.Bools(' '.join('b'+str(i) for i in range(24)))
def h(i,j,*K):return b[INDEX[(min(i,j),max(i,j),sum(1<<k for k in K))]]
s=z3.Solver()
for i,j,k in it.permutations(range(4),3):
 l=next(v for v in range(4) if v not in (i,j,k))
 for L in ((),(l,)):
  a,c,d,e,f=h(i,j,*L),h(i,k,j,*L),h(i,j,k,*L),h(i,k,*L),h(j,k,*L)
  s.add(z3.Implies(z3.And(a,c),z3.And(d,e)),z3.Implies(z3.And(d,c),z3.And(a,e)),z3.Implies(z3.And(a,e),z3.And(d,c)),z3.Implies(z3.And(a,d),z3.Or(e,f)))
gauss=[];allm=[]
def extra(m):
 def q(i,j,*K):return bool(m&(1<<INDEX[(min(i,j),max(i,j),sum(1<<k for k in K))]))
 for i,j,k,l in it.permutations(range(4)):
  rules=[([q(i,j),q(k,l),q(i,k,j,l),q(j,l,i,k)],q(i,k)),([q(i,j),q(k,l,i),q(k,l,j),q(i,j,k,l)],q(k,l)),([q(i,j),q(j,l,k),q(k,l,i),q(i,k,j,l)],q(i,k)),([q(i,j,k),q(i,k,l),q(i,l,j)],q(i,j)),([q(i,j,k),q(i,k,l),q(j,l,i),q(k,l,j)],q(i,j))]
  if any(all(p) and not c for p,c in rules):return False
 return True
while s.check()==z3.sat:
 model=s.model();vals=[z3.is_true(model.eval(x,model_completion=True)) for x in b]
 m=sum(1<<i for i,v in enumerate(vals) if v);allm.append(m)
 if extra(m):gauss.append(m)
 s.add(z3.Or([x!=v for x,v in zip(b,vals)]))
types=sorted(set(map(canonical,gauss)))
assert len(allm)==679 and len(set(map(canonical,allm)))==58
assert len(gauss)==629 and len(types)==53
binary=json.loads((ROOT/'gaussian_binary_ci4_rational_representations.json').read_text())
by={r['canonical_mask']:r for r in binary['types']}
assert set(types)<=by.keys()
records=[by[m] for m in types]
from collections import Counter
result={'gaussoids_labeled':679,'gaussoid_types':58,'gaussian_labeled':629,'gaussian_types':53,'binary_matches':53,'missing':[],'gaussian_masks':types,'binary_encoding_counts':{'rational_weights':len(records)}}
Path(__file__).with_name('comparison.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result,indent=2))
