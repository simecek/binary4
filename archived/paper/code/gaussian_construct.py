#!/usr/bin/env python3
"""Construct an exact positive rational binary representative of a rational 4x4 covariance.

Usage: python gaussian_construct.py covariance.json
The JSON input is a 4x4 array of integers or rational strings; floats are rejected.
"""
import itertools as it,json,math,sys
from pathlib import Path
import sympy as sp
ROOT=Path(__file__).resolve().parents[1]
STATES=list(it.product((-1,1),repeat=4))
PAIRS=list(it.combinations(range(4),2))
STATEMENTS=[(i,j,K) for i,j in PAIRS for K in range(16) if not K&((1<<i)|(1<<j))]
INDEX={s:i for i,s in enumerate(STATEMENTS)}

def covariance_mask(A):
 return sum(1<<b for b,(i,j,K) in enumerate(STATEMENTS)
            if A.extract([i]+[k for k in range(4) if K>>k&1],[j]+[k for k in range(4) if K>>k&1]).det()==0)

def binary_mask(w):
 result=0
 for bit,(i,j,K) in enumerate(STATEMENTS):
  ks=[k for k in range(4) if K>>k&1];ds=[]
  for ctx in it.product((-1,1),repeat=len(ks)):
   q=[[0,0],[0,0]]
   for x,v in zip(STATES,w):
    if all(x[k]==z for k,z in zip(ks,ctx)):q[(x[i]+1)//2][(x[j]+1)//2]+=v
   ds.append(sp.simplify(q[0][0]*q[1][1]-q[0][1]*q[1][0]))
  if all(d==0 for d in ds):result|=1<<bit
 return result

def switched_nonpositive(K):
 for d in it.product((-1,1),repeat=4):
  if all(d[i]*d[j]*K[i,j]<=0 for i,j in PAIRS):return True
 return False

def faithful(A,K):
 m=covariance_mask(A)
 for bit,(i,j,C) in enumerate(STATEMENTS):
  seen={i};queue=[i]
  while queue:
   a=queue.pop()
   for b in range(4):
    if b not in seen and not C>>b&1 and K[a,b]!=0:seen.add(b);queue.append(b)
  if j in seen and m>>bit&1:return False
 return True

def symmetric(A):
 R=A.applyfunc(lambda x:x)
 for i in range(4):
  for j in range(4):R[i,j]=sp.simplify(A[i,j]/sp.sqrt(A[i,i]*A[j,j]))
 # Rational output is required by this executable guide; the analytic formula
 # also applies to irrational coefficients when its positivity test succeeds.
 if not all(v.is_Rational for v in R):return None
 mask=covariance_mask(R);ts=[]
 for i,j in PAIRS:
  k,l=[v for v in range(4) if v not in (i,j)]
  if mask>>INDEX[i,j,(1<<k)|(1<<l)]&1:ts.append(R[i,k]*R[j,l]+R[i,l]*R[j,k]-R[i,j]*R[k,l])
 a=[1+sum(R[i,j]*x[i]*x[j] for i,j in PAIRS) for x in STATES]
 q=[math.prod(x) for x in STATES];L=max(-v for v,z in zip(a,q) if z==1);U=min(v for v,z in zip(a,q) if z==-1)
 if ts and len(set(ts))!=1:return None
 t=ts[0] if ts else (L+U)/2
 if not L<t<U:return None
 return [v+t*z for v,z in zip(a,q)]

def lookup(mask):
 records=json.loads((ROOT/'code/gaussian/four_variable/gaussian_binary_ci4_rational_representations.json').read_text())['types']
 by={r['canonical_mask']:r for r in records}
 for perm in it.permutations(range(4)):
  transformed=sum(1<<INDEX[min(perm[i],perm[j]),max(perm[i],perm[j]),sum(1<<perm[k] for k in range(4) if C>>k&1)] for bit,(i,j,C) in enumerate(STATEMENTS) if mask>>bit&1)
  if transformed in by:
   w=list(map(sp.Rational,by[transformed]['weights']));out=[]
   for x in STATES:
    y=[0]*4
    for i in range(4):y[perm[i]]=(x[i]+1)//2
    out.append(w[sum(y[k]<<(3-k) for k in range(4))])
   return out
 raise ValueError('The Gaussian mask is absent from the certified catalogue.')

def construct(values):
 if len(values)!=4 or any(len(r)!=4 for r in values):raise ValueError('Expected a 4x4 matrix.')
 if any(isinstance(x,(float,bool)) or not isinstance(x,(int,str)) for r in values for x in r):raise ValueError('Use exact integers or rational strings, not floats.')
 A=sp.Matrix([[sp.Rational(x) for x in r] for r in values])
 if A!=A.T or any(A[:k,:k].det()<=0 for k in range(1,5)):raise ValueError('The matrix must be symmetric positive definite.')
 K=A.inv();mask=covariance_mask(A)
 if switched_nonpositive(K):
  stage='signed_precision';w=[sp.prod(1-K[i,j]*x[i]*x[j]/(K[i,i]+K[j,j]) for i,j in PAIRS) for x in STATES]
 elif faithful(A,K):
  stage='graph_faithful';w=[sp.Integer(2)**sum(K[i,j]!=0 and x[i]==x[j] for i,j in PAIRS) for x in STATES]
 else:
  w=symmetric(A);stage='symmetric' if w is not None else 'lookup'
  if w is None:w=lookup(mask)
 assert all(v>0 for v in w) and binary_mask(w)==mask
 den=sp.ilcm(*[v.q for v in w]);integers=[int(v*den) for v in w];d=math.gcd(*integers);integers=[v//d for v in integers]
 return {'stage':stage,'input_ci_mask':mask,'state_order':[''.join(str((v+1)//2) for v in x) for x in STATES], 'weights':list(map(str,integers)),'weight_sum':str(sum(integers)),'exact_mask_verified':True}

if __name__=='__main__':
 if len(sys.argv)!=2:raise SystemExit(__doc__)
 print(json.dumps(construct(json.loads(Path(sys.argv[1]).read_text())),indent=2))
