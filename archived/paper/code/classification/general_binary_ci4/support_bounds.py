"""Necessary support and connected-support intersection tests; standard library."""
import sys,json,itertools as it,time
from pathlib import Path
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent/'binary_ci4'))
from catalogue import STATEMENTS,INDEX,bit,labels,canonical,MAPS,transform
STATES=list(it.product((0,1),repeat=4))
TABLES=[]
for i,j,K in STATEMENTS:
    ks=[k for k in range(4) if K>>k&1];ctxs=[]
    for ctx in it.product((0,1),repeat=len(ks)):
        cells=[]
        for a,b in it.product((0,1),repeat=2):
            cells.append(sum(1<<n for n,x in enumerate(STATES)
                             if x[i]==a and x[j]==b and all(x[k]==v for k,v in zip(ks,ctx))))
        ctxs.append(cells)
    TABLES.append(ctxs)
RECTANGULAR={0,1,2,3,4,5,8,10,12,15}
THIN=RECTANGULAR-{15}
INTER=[]
for i,j,k in it.permutations(range(4),3):
    l=next(v for v in range(4) if v not in (i,j,k))
    for L in (0,1<<l):
        INTER.append((bit(i,j,L|1<<k)|bit(i,k,L|1<<j),
                      bit(i,j,L)|bit(i,k,L),bit(j,k,L)))

def signature(s):
    forced=possible=connected=0
    for n,tabs in enumerate(TABLES):
        pats=[sum(1<<i for i,c in enumerate(tab) if c&s) for tab in tabs]
        if all(p in RECTANGULAR for p in pats):possible|=1<<n
        if all(p in THIN for p in pats):forced|=1<<n
        if all(p not in (6,9) for p in pats):connected|=1<<n
    return forced,possible,connected

def main():
    start=time.time();sigs={}
    for s in range(1,65535):
        sigs.setdefault(signature(s),s)
    print('Proper-support signatures',len(sigs),'seconds',round(time.time()-start,2),flush=True)
    candidates=json.loads((ROOT.parent/'binary_ci4/candidates.json').read_text())['binary_candidates']
    positive=set(json.loads((ROOT.parent/'positive_binary_ci_preprint/classification_audit.json').read_text())['survivors'])
    surviving=[];excluded=[];feasible={}
    for m in candidates:
        if m in positive:
            surviving.append(m);continue
        failures=[conn for premise,conclusion,conn in INTER if m&premise==premise and m&conclusion!=conclusion]
        incompatible_conn=0
        for b in failures:incompatible_conn|=b
        ok=[s for (f,p,c),s in sigs.items() if f&m==f and m&p==m and not c&incompatible_conn]
        if ok:surviving.append(m);feasible[str(m)]=ok
        else:excluded.append(m)
    old={x['canonical_mask'] for x in json.loads((ROOT.parent/'binary_ci4/all_verified.json').read_text())}
    lower=old|positive
    assert lower<=set(surviving),lower-set(surviving)
    result=dict(initial_upper=len(candidates),initial_lower=len(lower),upper=len(surviving),
                support_signatures=len(sigs),excluded=[dict(mask=m,ci=labels(m)) for m in excluded],
                survivors=surviving,unwitnessed=sorted(set(surviving)-lower),
                proper_support_representatives=feasible)
    (ROOT/'support_bounds.json').write_text(json.dumps(result,indent=2)+'\n')
    print('Bounds',len(lower),len(surviving),'new exclusions',len(excluded),'unwitnessed',len(result['unwitnessed']),flush=True)
    print('Candidate support counts',sorted((len(v),k) for k,v in feasible.items())[:20],flush=True)

if __name__=='__main__':main()
