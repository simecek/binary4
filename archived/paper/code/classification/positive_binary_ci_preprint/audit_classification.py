#!/usr/bin/env python3
"""Reconstruct the exhaustive upper bound and compare with the JSON supplement.
No numerical search or nonlinear solver is used by this upper-bound audit.
"""
import json
from pathlib import Path
from catalogue import discrete_catalogue,intersection,weak_transitivity,labels
from positive_rules import RULES
from lemma20_refinement import violations as lemma_violations
from final_refinement import new_violations
ROOT=Path(__file__).resolve().parent

def main():
 labeled,types,_=discrete_catalogue()
 assert len(labeled)==18478 and len(types)==1098
 survivors=set(types);stages=[];rejections=[]
 def filter_stage(name,expected,violation):
  nonlocal survivors
  removed=[]
  for m in sorted(survivors):
   v=violation(m)
   if v:
    removed.append(m);rejections.append({'canonical_mask':m,'ci_labels':labels(m),'rule':name,'instantiation':v})
  survivors-=set(removed)
  assert len(survivors)==expected,(name,len(survivors),expected)
  stages.append({'rule':name,'new_exclusions':len(removed),'remaining_types':len(survivors)})
  print(stages[-1],flush=True)
 filter_stage('Intersection (2.4)',369,lambda m:not intersection(m))
 filter_stage('Binary weak transitivity (Proposition 2.4)',218,lambda m:not weak_transitivity(m))
 for (name,rule),label,expected in zip(RULES[:4],['Proposition 3.2','Proposition 4.4','Proposition 4.5','Proposition 4.6'],[178,173,172,166]):
  filter_stage(label,expected,rule)
 filter_stage('Propositions 3.4, 4.1, and 3.8',159,lambda m:[v for v in lemma_violations(m) if v['rule'] in ['ii','iii_corrected','iv']])
 for name,label,expected in [('one_dimensional_residual','Proposition 4.2',158),('switch_with_side_ci','Proposition 3.7',156),('correlation_cycle','Proposition 3.9',155)]:
  filter_stage(label,expected,lambda m,name=name:[v for v in new_violations(m) if v['rule']==name])
 assert all(RULES[4][1](m) is None for m in survivors)
 data=json.loads((ROOT/'positive_binary_ci4_representations.json').read_text())
 witnessed={r['canonical_mask'] for r in data['types']}
 assert len(witnessed)==155 and witnessed==survivors
 verification_path=ROOT/'representation_verification.json'
 assert verification_path.exists(),'Run verify_representations.py first.'
 v=json.loads(verification_path.read_text())
 assert v['verified_types']==155 and v['all_strictly_positive'] and v['all_complete_ci_masks_verified']
 assert {r['canonical_mask'] for r in v['records']}==survivors
 result={'discrete_labeled':18478,'discrete_types':1098,'stages':stages,'lower_bound':155,'upper_bound':155,'survivors':sorted(survivors),'unresolved':[],'rejections':rejections}
 (ROOT/'classification_audit.json').write_text(json.dumps(result,indent=2)+'\n')
 print('LOWER = UPPER = 155; no unresolved types.',flush=True)
if __name__=='__main__':main()
