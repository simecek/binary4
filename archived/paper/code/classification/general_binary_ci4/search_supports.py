"""Exact real-algebraic feasibility over an exhaustive set of binary supports.

Variable-state flips preserve every CI. They reduce proper supports to 4334
orbits. No variable permutations or restrictions on the positive weights are
used. UNSAT is an exclusion only when every compatible support is UNSAT.
"""
import sys,json,time,itertools as it,math,argparse
from pathlib import Path
from fractions import Fraction as F
from concurrent.futures import ProcessPoolExecutor,as_completed
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent/'binary_ci4/deps'))
import z3
from support_bounds import signature,INTER,TABLES,STATES
sys.path.insert(0,str(ROOT.parent/'binary_ci4'))
from catalogue import labels,ci_of_distribution,canonical

def flip(s,a):return sum(1<<(i^a) for i in range(16) if s>>i&1)

def support_orbits():
    seen=set();out=[]
    for s in range(1,65535):
        if s in seen:continue
        orbit={flip(s,a) for a in range(16)};seen|=orbit
        out.append((s,signature(s)))
    assert len(out)==4334 and len(seen)==65534
    return out

def compatible(m,sig):
    f,p,c=sig
    if f&m!=f or m&p!=m:return False
    return not any(c&conn and m&pre==pre and m&post!=post for pre,post,conn in INTER)

def encode(m,support,timeout):
    active=[i for i in range(16) if support>>i&1]
    w=[z3.Real('w'+str(i)) if i in active else z3.RealVal(0) for i in range(16)]
    solver=z3.SolverFor('QF_NRA');solver.set(timeout=timeout,random_seed=17)
    solver.add(w[active[0]]==1,*[w[i]>0 for i in active])
    dets=[]
    for n,contexts in enumerate(TABLES):
        ds=[]
        for cells in contexts:
            q=[sum((w[i] for i in active if cell>>i&1),z3.RealVal(0)) for cell in cells]
            ds.append(z3.simplify(q[0]*q[3]-q[1]*q[2]))
        dets.append(ds)
        solver.add(z3.And(*[v==0 for v in ds]) if m>>n&1 else z3.Or(*[v!=0 for v in ds]))
    return solver,w,dets

def solve_target(task):
    m,supports,timeout,previous=task
    prior={x['support']:x for x in previous.get('attempts',[])}
    attempts=[];unknown=False
    for support in sorted(supports,key=lambda s:(s.bit_count(),s)):
        if support in prior and prior[support]['status']=='unsat':
            attempts.append(prior[support]);continue
        solver,w,dets=encode(m,support,timeout);start=time.time();status=solver.check()
        attempt=dict(support=support,status=str(status),seconds=round(time.time()-start,5),timeout_ms=timeout)
        attempts.append(attempt)
        if status==z3.unknown:unknown=True
        if status==z3.sat:
            model=solver.model();vals=[z3.simplify(model.eval(v,model_completion=True)) for v in w]
            assert all(z3.is_true(z3.simplify(v>=0)) for v in vals)
            actual=0
            for ix,ds in enumerate(dets):
                truth=[z3.simplify(z3.substitute(v, *zip(w,vals))==0) for v in ds]
                assert all(z3.is_true(v) or z3.is_false(v) for v in truth)
                if all(z3.is_true(v) for v in truth):actual|=1<<ix
            assert actual==m,(actual,m)
            witness=dict(canonical_mask=m,ci=labels(m),support=support,
                         exact_cell_expressions=[v.sexpr() for v in vals])
            if all(z3.is_rational_value(v) for v in vals):
                f=[F(v.numerator_as_long(),v.denominator_as_long()) for v in vals]
                den=math.lcm(*(v.denominator for v in f));weights=[int(v*den) for v in f]
                g=math.gcd(*weights);weights=[v//g for v in weights]
                assert ci_of_distribution(zip(STATES,weights))==m
                witness.update(kind='rational',weights=weights,denominator=sum(weights))
            else:witness.update(kind='algebraic',exact_smt2=solver.sexpr())
            return dict(mask=m,status='sat',compatible_support_count=len(supports),attempts=attempts,witness=witness)
    return dict(mask=m,status='unknown' if unknown else 'unsat',compatible_support_count=len(supports),attempts=attempts)

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--timeout',type=int,default=250);ap.add_argument('--workers',type=int,default=4);args=ap.parse_args()
    base=json.loads((ROOT/'support_bounds.json').read_text());orbits=support_orbits()
    existing=json.loads((ROOT/'support_search.json').read_text()) if (ROOT/'support_search.json').exists() else {}
    tasks=[]
    for m in base['unwitnessed']:
        old=existing.get(str(m),{})
        if old.get('status') in ('sat','unsat'):continue
        supports=[s for s,sig in orbits if compatible(m,sig)]
        tasks.append((m,supports,args.timeout,old))
    tasks.sort(key=lambda t:len(t[1]))
    print('Targets',len(tasks),'support orbits',len(orbits),'compatible jobs',sum(len(t[1]) for t in tasks),flush=True)
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        fs=[pool.submit(solve_target,t) for t in tasks]
        for fut in as_completed(fs):
            r=fut.result();existing[str(r['mask'])]=r
            (ROOT/'support_search.json').write_text(json.dumps(existing,indent=2)+'\n')
            print(r['mask'],r['status'],'supports',r['compatible_support_count'],'tried',len(r['attempts']),r.get('witness',{}).get('kind',''),flush=True)
    from collections import Counter
    print('TOTAL',dict(Counter(v['status'] for v in existing.values())),flush=True)

if __name__=='__main__':main()
