import itertools as it,json,sympy as s
from pathlib import Path
ST=list(it.product((0,1),repeat=4))
CI=[(i,j,tuple(k for k in range(4) if c>>k&1)) for i,j in it.combinations(range(4),2) for c in range(16) if not c&((1<<i)|(1<<j))]
def name(ci):
 i,j,c=ci;return 'ABCD'[i]+'ABCD'[j]+'|'+''.join('ABCD'[k] for k in c)
def equations(support):
 active=[k for k in range(16) if support>>k&1];v=s.symbols('a:'+str(len(active)));w=dict(zip(active,v));out=[]
 for ci in CI:
  i,j,c=ci;ds=[]
  for ctx in it.product((0,1),repeat=len(c)):
   q={(u,t):sum(w.get(k,0) for k,x in enumerate(ST) if (x[i],x[j])==(u,t) and tuple(x[l] for l in c)==ctx) for u,t in it.product((0,1),repeat=2)}
   ds.append(s.expand(q[0,0]*q[1,1]-q[0,1]*q[1,0]))
  out.append(ds)
 return active,v,out
if __name__=='__main__':
 import sys
 m,sp=map(int,sys.argv[1:]);active,v,ds=equations(sp)
 print('states',list(zip([ST[k] for k in active],v)))
 print('CI', [name(ci) for n,ci in enumerate(CI) if m>>n&1])
 for n,d in enumerate(ds):
  if m>>n&1: print(name(CI[n]),[s.factor(x) for x in d])
 G=s.groebner([x for n,d in enumerate(ds) if m>>n&1 for x in d],*v)
 print('GB',list(G))
 for n,d in enumerate(ds):
  if not m>>n&1 and all(G.reduce(x)[1]==0 for x in d):print('forced',name(CI[n]))
