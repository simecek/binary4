#!/usr/bin/env python3
"""Verify the standalone JSON supplement without rerunning any witness search.
Usage: python verify_representations.py [representations.json] [report.json]
Dependencies: sympy==1.14.0, z3-solver==5.1.0 (Python 3.10+).
"""
import itertools as it
import json
import sys
from fractions import Fraction as Q
from pathlib import Path

N=range(4)
STATES=list(it.product(range(2),repeat=4))
STM=[(i,j,C) for i,j in it.combinations(N,2) for C in range(16) if not C&((1<<i)|(1<<j))]
INDEX={s:k for k,s in enumerate(STM)}
MAPS=[]
for p in it.permutations(N):
 MAPS.append([INDEX[(min(p[i],p[j]),max(p[i],p[j]),sum(1<<p[k] for k in N if C>>k&1))] for i,j,C in STM])
def canonical(m):return min(sum(1<<mp[k] for k in range(24) if m>>k&1) for mp in MAPS)
def labels(m):return [f'{i+1}{j+1}|'+''.join(str(k+1) for k in N if C>>k&1) for n,(i,j,C) in enumerate(STM) if m>>n&1]

def ci_checks(weights,is_zero,zero=0):
 mask=0;checks=[]
 for k,(i,j,C) in enumerate(STM):
  contexts=sorted({tuple(x[a] for a in N if C>>a&1) for x in STATES})
  vanishing=[]
  for c in contexts:
   table=[]
   for a,b in it.product(range(2),repeat=2):
    table.append(sum((w for x,w in zip(STATES,weights) if x[i]==a and x[j]==b and tuple(x[t] for t in N if C>>t&1)==c),zero))
   vanishing.append(is_zero(table[0]*table[3]-table[1]*table[2]))
  present=all(vanishing)
  if present:mask|=1<<k
  checks.append({'bit':k,'independent':present,'nonzero_context_indices':[a for a,b in enumerate(vanishing) if not b]})
 return mask,checks

def interval_add(a,b):return a[0]+b[0],a[1]+b[1]
def interval_mul(a,b):
 values=[x*y for x in a for y in b];return min(values),max(values)
def interval_poly(coeff,interval):
 y=Q(0),Q(0)
 for c in reversed(coeff):y=interval_add(interval_mul(y,interval),(Q(c),Q(c)))
 return y

def polynomial(coeff,t):
 import sympy as S
 return S.Poly.from_list([S.Rational(c) for c in reversed(coeff)],t,domain=S.QQ)
def validate_generator(g):
 import sympy as S
 t=S.Symbol('t');p=polynomial(g['polynomial_coefficients_ascending'],t)
 lo,hi=[S.Rational(v) for v in g['isolating_interval']]
 assert lo<hi and p.eval(lo)!=0 and p.eval(hi)!=0
 assert p.count_roots(lo,hi)==1
 if 'real_root_index_one_based' in g:
  assert p.count_roots(-S.oo,lo)+1==g['real_root_index_one_based']
 return t,p,(Q(str(lo)),Q(str(hi)))

def verify_record(record):
 rep=record['representation'];enc=rep['encoding']
 if enc=='rational_weights':
  w=[Q(a) for a in rep['weights']]
  assert len(w)==16 and all(a>0 for a in w)
  assert sum(w)==Q(rep['weight_sum'])
  mask,checks=ci_checks(w,lambda x:x==0)
 elif enc=='real_algebraic_weights':
  import z3
  roots={}
  for name,g in rep['algebraic_numbers'].items():
   validate_generator(g)
   terms=[]
   for k,c in enumerate(g['polynomial_coefficients_ascending']):
    if Q(c)==0:continue
    c=z3.RealVal(c).sexpr()
    terms.append(c if k==0 else f'(* {c} x)' if k==1 else f'(* {c} (^ x {k}))')
   polynomial_text='(+ '+' '.join(terms)+')'
   expression=f"(root-obj {polynomial_text} {g['real_root_index_one_based']})"
   roots[name]=z3.simplify(z3.parse_smt2_string('(declare-const value Real) (assert (= value '+expression+'))')[0].arg(1))
   lo,hi=g['isolating_interval'];v=roots[name]
   assert z3.is_true(z3.simplify(v>z3.RealVal(lo))) and z3.is_true(z3.simplify(v<z3.RealVal(hi)))
  w=[z3.RealVal(v) if isinstance(v,str) else roots[v['root']] for v in rep['weights']]
  assert len(w)==16 and all(z3.is_true(z3.simplify(v>0)) for v in w)
  def is_zero(v):
   test=z3.simplify(v==0)
   assert z3.is_true(test) or z3.is_false(test)
   return z3.is_true(test)
  mask,checks=ci_checks(w,is_zero)
 elif enc=='number_field_weights':
  import sympy as S
  t,p,interval=validate_generator(rep['generator']);assert p.is_irreducible
  w=[]
  for cell in rep['weights']:
   nc=cell['numerator_coefficients_ascending'];dc=cell['denominator_coefficients_ascending']
   ni=interval_poly(nc,interval);di=interval_poly(dc,interval)
   assert ni[0]>0 and di[0]>0 or ni[1]<0 and di[1]<0
   n=polynomial(nc,t);d=polynomial(dc,t)
   assert not d.rem(p).is_zero
   w.append((n*S.invert(d,p)).rem(p))
  assert len(w)==16
  mask,checks=ci_checks(w,lambda v:v.rem(p).is_zero,S.Poly(0,t,domain=S.QQ))
 else:raise ValueError('Unknown representation encoding: '+enc)
 assert mask==record['canonical_mask'] and canonical(mask)==mask
 assert record['ci_labels']==labels(mask)
 assert record['type_id']==f'PB4-{mask:08d}'
 return {'type_id':record['type_id'],'canonical_mask':mask,'encoding':enc,'strictly_positive':True,'complete_ci_mask_verified':True,'checks':checks}

def main():
 src=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).with_name('positive_binary_ci4_representations.json')
 dst=Path(sys.argv[2]) if len(sys.argv)>2 else src.with_name('representation_verification.json')
 data=json.loads(src.read_text())
 assert data['format_version']==1 and data['number_of_types']==155
 assert data['states']==[''.join(map(str,x)) for x in STATES]
 expected=[{'bit':k,'i':i+1,'j':j+1,'conditioning':[c+1 for c in N if C>>c&1]} for k,(i,j,C) in enumerate(STM)]
 assert data['statement_order']==expected
 records=data['types'];assert len(records)==155
 assert len({r['canonical_mask'] for r in records})==155
 output=[]
 for r in records:
  output.append(verify_record(r));print('VERIFIED',r['type_id'],flush=True)
 result={'verified_types':len(output),'all_strictly_positive':True,'all_complete_ci_masks_verified':True,'records':output}
 dst.write_text(json.dumps(result,indent=2)+'\n');print('TOTAL VERIFIED',len(output),flush=True)
if __name__=='__main__':main()
