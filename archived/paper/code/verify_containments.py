"""Exact labeled counts and constructive positive-discrete intersection bound."""
import json,sys,itertools as it
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'code/classification/binary_ci4'))
from catalogue import MAPS,transform,canonical,discrete_catalogue,intersection,bit

def main():
 counts={};families={}
 for name,file in [('positive','data/positive_binary_ci4_representations.json'),('general','data/general_binary_ci4_rational_representations.json'),('gaussian','code/gaussian/four_variable/gaussian_binary_ci4_rational_representations.json')]:
  types={r['canonical_mask'] for r in json.loads((ROOT/file).read_text())['types']};labeled={transform(m,p) for m in types for p in MAPS};families[name]=labeled;counts[name]={'types':len(types),'labeled':len(labeled)}
 full,types,_=discrete_catalogue();counts['discrete']={'types':len(types),'labeled':len(full)}
 assert families['gaussian']<families['positive']<families['general']<full
 chains={(1<<24)-1:[]}
 for seed in sorted(families['positive']):
  for model,chain in list(chains.items()):
   new=model&seed
   if new not in chains:chains[new]=chain+[seed]
 for model,chain in chains.items():
  got=(1<<24)-1
  for seed in chain:assert seed in families['positive'];got&=seed
  assert got==model
 # Every generator preserves the resulting set; together with explicit chains this proves exact closure.
 assert all(model&seed in chains for model in chains for seed in families['positive'])
 lower_types={canonical(m) for m in chains};assert len(chains)==4901 and len(lower_types)==315
 def spohn(m):
  for a,b,c,d in it.permutations(range(4)):
   prem=bit(a,b,(1<<c)|(1<<d))|bit(c,d,(1<<a)|(1<<b))|bit(c,d,1<<a)
   if m&prem==prem and bool(m&bit(c,d,1<<b))!=bool(m&bit(c,d)):return False
  return True
 upper={m for m in full if intersection(m) and spohn(m)}
 assert len(upper)==5547 and len({canonical(m) for m in upper})==356 and set(chains)<=upper
 report={'counts':counts,'positive_discrete_lower_types':315,'positive_discrete_lower_labeled':4901,'positive_discrete_upper_types':356,'positive_discrete_upper_labeled':5547,'upper_source':'Simecek PGM2006 Lemmas2–3/Theorem1','intersection_chains':{str(m):c for m,c in sorted(chains.items())},'all_verified':True}
 (ROOT/'audit/containment_counts.json').write_text(json.dumps(report,indent=2)+'\n')
 print({k:v for k,v in report.items() if k!='intersection_chains'})
if __name__=='__main__':main()
