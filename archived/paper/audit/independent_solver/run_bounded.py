"""Resume exact cvc5 checks with a hard wall limit per child process."""
from pathlib import Path
import concurrent.futures as cf,json,subprocess,sys,time
OUT=Path(__file__).resolve().parent

def check(case):
 start=time.monotonic()
 code='import json; from run_cvc5 import check; print(json.dumps(check(json.loads('+repr(json.dumps(case))+'))))'
 try:
  p=subprocess.run([sys.executable,'-c',code],cwd=OUT,text=True,capture_output=True,timeout=3)
  if p.returncode:raise RuntimeError(p.stderr[-500:])
  row=json.loads(p.stdout.strip().splitlines()[-1])
 except subprocess.TimeoutExpired:row=dict(case,solver='cvc5',solver_version='1.3.4',status='timeout',hard_wall_limit_seconds=3,seconds=round(time.monotonic()-start,3))
 except Exception as e:row=dict(case,solver='cvc5',status='error',error=str(e))
 return row

if __name__=='__main__':
 cases=json.loads((OUT/'manifest.json').read_text())['cases'];old=[json.loads(l) for l in (OUT/'results.jsonl').read_text().splitlines()]
 good={(r['mask'],r['support']):r for r in old if r['status']=='unsat'}
 pending=[c for c in cases if (c['mask'],c['support']) not in good]
 start=time.monotonic();results=list(good.values())
 with (OUT/'bounded_results.jsonl').open('w') as f,cf.ThreadPoolExecutor(4) as pool:
  for r in results:f.write(json.dumps(r)+'\n')
  f.flush()
  for r in pool.map(check,pending):
   results.append(r);f.write(json.dumps(r)+'\n');f.flush()
 counts={s:sum(r['status']==s for r in results) for s in set(r['status'] for r in results)}
 assert len(results)==len({(r['mask'],r['support']) for r in results})==475
 summary={'solver':'cvc5','version':'1.3.4','expected_cases':475,'completed_cases':475,'status_counts':counts,'resumed_verified':len(good),'hard_limit_seconds':3,'seconds':round(time.monotonic()-start,2),'all_independently_unsat':counts.get('unsat')==475}
 (OUT/'summary.json').write_text(json.dumps(summary,indent=2)+'\n');print(summary)
