"""Standard-library exact CI masks on four binary variables."""
import itertools as it
from fractions import Fraction
STATES=list(it.product((0,1),repeat=4))
STATEMENTS=[(i,j,K) for i,j in it.combinations(range(4),2) for K in range(16) if not K&((1<<i)|(1<<j))]
INDEX={s:i for i,s in enumerate(STATEMENTS)}
def labels(m):
 return [str(i+1)+str(j+1)+'|'+''.join(str(k+1) for k in range(4) if K>>k&1) for ix,(i,j,K) in enumerate(STATEMENTS) if m>>ix&1]
def canonical(m):
 masks=[]
 for p in it.permutations(range(4)):
  n=0
  for ix,(i,j,K) in enumerate(STATEMENTS):
   if m>>ix&1:
    c=sum(1<<p[k] for k in range(4) if K>>k&1)
    n|=1<<INDEX[min(p[i],p[j]),max(p[i],p[j]),c]
  masks.append(n)
 return min(masks)
def determinants(weights):
 out=[]
 for i,j,K in STATEMENTS:
  ks=[k for k in range(4) if K>>k&1];ds=[]
  for ctx in it.product((0,1),repeat=len(ks)):
   q=[[0,0],[0,0]]
   for x,w in zip(STATES,weights):
    if all(x[k]==c for k,c in zip(ks,ctx)):q[x[i]][x[j]]+=w
   ds.append(q[0][0]*q[1][1]-q[0][1]*q[1][0])
  out.append(ds)
 return out
