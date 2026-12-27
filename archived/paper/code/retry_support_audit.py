"""Retry unknown support queries with alternate NLSAT search seeds, without changing constraints."""
from pathlib import Path
import hashlib,json,shutil,time
import z3
ROOT=Path(__file__).resolve().parents[1]

def retry(work,audit_dir):
 path=work/'classification/general_binary_ci4/infeasibility_audit.json'
 report=json.loads(path.read_text());shutil.copy2(path,audit_dir/'infeasibility_before_retry.json')
 manifest=json.loads((ROOT/'audit/independent_solver/manifest.json').read_text())
 queries={(r['mask'],r['support']):r for r in manifest['cases']};attempts=[]
 for row in report['cases']:
  if row['status']=='unsat':continue
  if row['status']!='unknown':return False
  query=queries[row['mask'],row['support']];raw=(ROOT/'audit/independent_solver/queries'/query['query']).read_bytes()
  assert hashlib.sha256(raw).hexdigest()==query['query_sha256']
  for seed in [0,1,2,42]:
   solver=z3.SolverFor('QF_NRA');solver.from_string(raw.decode().replace('(check-sat)',''));solver.set(timeout=10000,random_seed=seed)
   started=time.monotonic();result=str(solver.check());seconds=round(time.monotonic()-started,4)
   attempt={'mask':row['mask'],'support':row['support'],'seed':seed,'status':result,'seconds':seconds,'query_sha256':query['query_sha256']};attempts.append(attempt)
   if result=='unsat':
    row.update(status='unsat',retry=attempt,original_status='unknown');break
  if row['status']!='unsat':break
 (audit_dir/'support_retry.json').write_text(json.dumps(attempts,indent=2)+'\n')
 report['all_rechecked_unsat']=all(r['status']=='unsat' for r in report['cases'])
 path.write_text(json.dumps(report,indent=2)+'\n')
 return report['all_rechecked_unsat']
