"""Recheck every support infeasibility needed for the final upper bound."""
import json,time,hashlib,argparse,os
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor,as_completed
from search_supports import encode
from toric_search import solve as toric_solve
ROOT=Path(__file__).resolve().parent

def audit(task):
    m,s,method=task;start=time.time()
    if method=='toric':
        out=toric_solve((m,s,60000));status=out['status'];digest=None
    else:
        solver,_,_=encode(m,s,int(os.environ.get("CI_AUDIT_DIRECT_TIMEOUT_MS", "10000")))
        query=solver.sexpr()+'\n(check-sat)\n'
        path=ROOT/'smt_queries'/f'{m}_{s}.smt2';path.write_text(query)
        digest=hashlib.sha256(query.encode()).hexdigest()
        status=str(solver.check())
    return dict(mask=m,support=s,method=method,status=status,seconds=round(time.time()-start,4),query_sha256=digest)

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--fresh',action='store_true');args=parser.parse_args()
    r=json.loads((ROOT/'boundary_refinement.json').read_text());t=json.loads((ROOT/'toric_results.json').read_text())
    original=json.loads((ROOT/'support_search.json').read_text())
    (ROOT/'smt_queries').mkdir(exist_ok=True);tasks=[]
    for m in r['solver_excluded']:
        old={x['support']:x['status'] for x in original[str(m)]['attempts']}
        for s in r['allowed_supports'][str(m)]:
            method='direct' if old.get(s)=='unsat' else 'toric'
            if method=='toric':assert t[str(m)+':'+str(s)]['status']=='unsat'
            tasks.append((m,s,method))
    old=json.loads((ROOT/'infeasibility_audit.json').read_text()) if (ROOT/'infeasibility_audit.json').exists() else {'cases':[]}
    verified={} if args.fresh else {(x['mask'],x['support']):x for x in old['cases'] if x['status']=='unsat'}
    preferred={(x['mask'],x['support']):x['method'] for x in old['cases'] if x['status']=='unsat'}
    failed={(x['mask'],x['support']):x for x in old['cases'] if x['status']!='unsat'}
    pending=[]
    for m,s,method in tasks:
        if (m,s) in verified:continue
        method=preferred.get((m,s),method)
        if (m,s) in failed:method='toric' if failed[m,s]['method']=='direct' else 'direct'
        pending.append((m,s,method))
    print('Auditing',len(pending),'remaining support cases out of',len(tasks),'for',len(r['solver_excluded']),'types',flush=True)
    results=list(verified.values())
    with ProcessPoolExecutor(max_workers=4) as pool:
        for f in as_completed([pool.submit(audit,task) for task in pending]):
            x=f.result();results.append(x)
            if x['status']!='unsat':print('NOT CERTIFIED',x,flush=True)
            if len(results)%100==0:print('Checked',len(results),flush=True)
    results.sort(key=lambda x:(x['mask'],x['support']))
    report=dict(support_cases=len(results),excluded_types=len(r['solver_excluded']),
                all_rechecked_unsat=all(x['status']=='unsat' for x in results),cases=results)
    (ROOT/'infeasibility_audit.json').write_text(json.dumps(report,indent=2)+'\n')
    print('All rechecked UNSAT:',report['all_rechecked_unsat'],flush=True)
    assert report['all_rechecked_unsat']

if __name__=='__main__':main()
