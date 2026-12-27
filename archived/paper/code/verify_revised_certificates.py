#!/usr/bin/env python3
"""Verify revised rational witnesses and all construction-guide certificates."""
from pathlib import Path
import collections,hashlib,importlib.util,itertools as it,json
import sympy as sp
from gaussian_construct import binary_mask,covariance_mask,symmetric,construct,STATES
ROOT=Path(__file__).resolve().parents[1]

def read(p):return json.loads((ROOT/p).read_text())

def main():
 module_path=ROOT/'code/classification/positive_binary_ci_preprint/verify_representations.py'
 spec=importlib.util.spec_from_file_location('original_exact_verifier',module_path)
 verifier=importlib.util.module_from_spec(spec);spec.loader.exec_module(verifier)
 positive=read('data/positive_binary_ci4_representations.json');general=read('data/general_binary_ci4_rational_representations.json')
 pm={r['canonical_mask'] for r in positive['types']};gm={r['canonical_mask'] for r in general['types']}
 assert len(pm)==155 and len(gm)==275 and pm<=gm
 assert pm==set(read('code/classification/positive_binary_ci_preprint/classification_audit.json')['survivors'])
 assert gm==set(read('code/classification/general_binary_ci4/boundary_refinement.json')['survivors'])
 for r in positive['types']:verifier.verify_record(r)
 for r in general['types']:
  w=list(map(sp.Rational,r['representation']['weights']));assert len(w)==16 and min(w)>=0 and sum(w)>0
  assert sum(w)==sp.Rational(r['representation']['weight_sum'])
  assert binary_mask(w)==r['canonical_mask']==verifier.canonical(r['canonical_mask'])
 enc=collections.Counter(r['representation']['encoding'] for r in positive['types'])
 assert enc=={'rational_weights':148,'real_algebraic_weights':7}
 routes=collections.Counter();sy=read('data/symmetric_gaussian_representatives.json')['types']
 assert len(sy)==52 and len({r['canonical_mask'] for r in sy})==52
 for r in sy:
  A=sp.Matrix(r['correlation_matrix']);assert A==A.T and all(A[:k,:k].det()>0 for k in range(1,5))
  w=list(map(sp.Rational,r['weights']));assert min(w)>0 and w==w[::-1]
  assert covariance_mask(A)==binary_mask(w)==r['canonical_mask']
  assert binary_mask(symmetric(A))==r['canonical_mask']
  routes[construct(r['correlation_matrix'])['stage']]+=1
 A=sp.Matrix([['1','1/10','3/40','0'],['1/10','1','3/4','2/9'],['3/40','3/4','1','3/4'],['0','2/9','3/4','1']])
 for perm in it.permutations(range(4)):
  result=construct([[str(A[i,j]) for j in perm] for i in perm]);assert result['stage']=='lookup'
 routes['lookup']+=1
 assert dict(routes)=={'signed_precision':8,'graph_faithful':3,'symmetric':41,'lookup':1}
 for bad in [[[1.0]*4]*4,[[0]*4]*4,[[1]]]:
  try:construct(bad)
  except ValueError:pass
  else:raise AssertionError('Invalid matrix was accepted')
 hashes={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in (ROOT/'data').glob('*.json')}
 out={'general_rational_types':275,'positive_rational_types':148,'positive_algebraic_certificates':7,'positive_context_determinants':8370,'general_context_determinants':14850,'symmetric_gaussian_types':52,'symmetric_context_determinants':2808,'route_counts':dict(routes),'lookup_permutations_tested':24,'source_sha256':hashes,'all_checks_passed':True}
 (ROOT/'audit/revised_verification.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out,indent=2))
if __name__=='__main__':main()
