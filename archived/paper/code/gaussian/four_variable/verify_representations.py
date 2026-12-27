"""Verify all 53 rational binary representations using only Python integers."""
import json
from pathlib import Path
from ci_utils import determinants,canonical,labels
ROOT=Path(__file__).resolve().parent

def main():
 data=json.loads((ROOT/'gaussian_binary_ci4_rational_representations.json').read_text())
 seen=set();records=[]
 assert len(data['types'])==53
 for row in data['types']:
  w=list(map(int,row['weights']));assert len(w)==16 and min(w)>0
  assert sum(w)==int(row['weight_sum'])
  ds=determinants(w);assert sum(map(len,ds))==54
  mask=sum(1<<i for i,d in enumerate(ds) if not any(d))
  assert mask==row['canonical_mask']==canonical(mask)
  assert row['ci_labels']==labels(mask) and mask not in seen
  seen.add(mask)
  records.append({'canonical_mask':mask,'all_context_determinants':[[str(v) for v in d] for d in ds]})
 report={'verified_types':53,'all_rational':True,'all_strictly_positive':True,'all_complete_masks_verified':True,'distinct_canonical_masks':len(seen),'records':records}
 (ROOT/'verification_report.json').write_text(json.dumps(report,indent=2)+'\n')
 print('Verified 53 distinct positive rational binary CI types; all 54 context determinants checked per table.')
if __name__=='__main__':main()
