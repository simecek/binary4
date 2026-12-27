"""Exact verification of the Gaussian and boundary-binary five-variable example.
Uses only the Python standard library. No numerical tolerances.
"""
from fractions import Fraction as F
from itertools import product,combinations
from pathlib import Path
import json
ROOT=Path(__file__).resolve().parent
N=5
ST=[(i,j,K) for i,j in combinations(range(N),2) for K in range(1<<N) if not K&((1<<i)|(1<<j))]
XS=list(product((0,1),repeat=N))
SIGMA=[[7,1,2,2,2],[1,7,2,2,2],[2,2,7,1,2],[2,2,1,7,2],[2,2,2,2,2]]
WEIGHTS=[]
for a,b,c,d,e in XS:
 v=0
 if e==0 and c==d==0:v=1 if a==b==1 else 2
 if e==1 and a==b==1:v=1 if c==d==0 else 2
 WEIGHTS.append(v)

def det(M):
 A=[list(map(F,row)) for row in M];n=len(A);ans=F(1)
 for k in range(n):
  row=next((r for r in range(k,n) if A[r][k]),None)
  if row is None:return F(0)
  if row!=k:A[k],A[row]=A[row],A[k];ans=-ans
  pivot=A[k][k];ans*=pivot
  for r in range(k+1,n):
   factor=A[r][k]/pivot
   for j in range(k+1,n):A[r][j]-=factor*A[k][j]
 return ans

def main():
 leading=[det([row[:k] for row in SIGMA[:k]]) for k in range(1,6)]
 assert all(v>0 for v in leading)
 report=[];gaussian_mask=binary_mask=0
 for index,(i,j,K) in enumerate(ST):
  ks=[k for k in range(N) if K>>k&1]
  gdet=det([[SIGMA[r][c] for c in [j]+ks] for r in [i]+ks])
  contexts=[]
  for ctx in product((0,1),repeat=len(ks)):
   q=[[0,0],[0,0]]
   for x,w in zip(XS,WEIGHTS):
    if all(x[k]==v for k,v in zip(ks,ctx)):q[x[i]][x[j]]+=w
   contexts.append(q[0][0]*q[1][1]-q[0][1]*q[1][0])
  gi=gdet==0;bi=not any(contexts)
  assert gi==bi,(i,j,K,gdet,contexts)
  if gi:gaussian_mask|=1<<index
  if bi:binary_mask|=1<<index
  label=str(i+1)+str(j+1)+'|'+''.join(str(k+1) for k in ks)
  report.append({'ci':label,'holds':gi,'gaussian_minor':str(gdet),'binary_context_determinants':contexts})
 expected=[]
 for i in (0,1):
  for j in (2,3):
   for K in range(32):
    if K&16 and not K&((1<<i)|(1<<j)):expected.append((i,j,K))
 expected.extend([(0,1,12),(2,3,3)])
 expected_mask=sum(1<<ST.index(s) for s in expected)
 assert gaussian_mask==binary_mask==expected_mask
 assert len(report)==80 and sum(len(r['binary_context_determinants']) for r in report)==270
 assert sum(WEIGHTS)==14 and sum(w>0 for w in WEIGHTS)==8
 result={'positive_definite_gaussian':True,'leading_principal_minors':list(map(str,leading)),'covariance_matrix':SIGMA,'binary_weights':WEIGHTS,'weight_sum':14,'positive_binary_states':[{'state':''.join(map(str,x)),'weight':w} for x,w in zip(XS,WEIGHTS) if w],'common_ci_mask':str(gaussian_mask),'number_of_true_elementary_cis':18,'all_80_ci_truth_values_match':True,'number_of_binary_context_determinants':270,'checks':report}
 (ROOT/'certificate.json').write_text(json.dumps(result,indent=2)+'\n')
 print('Positive definite Gaussian: verified by exact principal minors',leading)
 print('Boundary binary representation: 8 positive cells, normalization 14')
 print('All 80 elementary CI truth values match; 270 binary context determinants checked.')
 print('The exclusion of strictly positive binary representations is proved in the accompanying note.')
if __name__=='__main__':main()
