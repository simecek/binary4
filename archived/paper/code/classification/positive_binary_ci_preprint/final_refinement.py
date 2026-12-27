"""Rows 10, 11 and 12 of Table 2 of the paper."""
import json,itertools as it
from catalogue import ROOT,bit,labels
from lemma20_refinement import violations as lemma_violations

def new_violations(m):
 out=[]
 for a,b,c,d in it.permutations(range(4)):
  def h(i,j,*K):return bool(m&bit(i,j,sum(1<<k for k in K)))
  def isolated(v):return all(m&bit(v,k,C) for k in range(4) if k!=v for C in range(16) if not C&((1<<v)|(1<<k)))
  rules={
   'one_dimensional_residual':(h(a,b,c,d) and h(a,b) and h(a,c) and h(a,d) and h(b,c) and h(b,d),isolated(a) or isolated(b)),
   'switch_with_side_ci':(h(a,b,d) and h(a,b,c,d) and h(a,c,b),h(a,c,d) or h(b,c,d) or h(b,c)),
   'correlation_cycle':(h(a,b,c) and h(a,b,d) and h(a,c,d) and h(b,c,d),h(a,d) or h(b,d))
  }
  for name,(prem,conc) in rules.items():
   if prem and not conc:out.append({'rule':name,'a':a+1,'b':b+1,'c':c+1,'d':d+1})
 return out

