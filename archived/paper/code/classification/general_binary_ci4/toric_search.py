"""Surjective positive monomial parametrization of full-conditional CI equations."""
import sys,json,itertools as it,time,math
from pathlib import Path
from fractions import Fraction as F
from concurrent.futures import ProcessPoolExecutor,as_completed
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent/'binary_ci4/deps'))
import sympy as sp
import z3
from support_bounds import TABLES,STATES
from catalogue import STATEMENTS,labels,ci_of_distribution

def parameterize(m,s):
    active=[i for i in range(16) if s>>i&1];index={v:k for k,v in enumerate(active)}
    eqs=[[int(k==0) for k in range(len(active))]]
    for n,(_,_,K) in enumerate(STATEMENTS):
        if K.bit_count()!=2 or not(m>>n&1):continue
        for cells in TABLES[n]:
            ix=[next((i for i in active if c>>i&1),None) for c in cells]
            if all(i is not None for i in ix):
                row=[0]*len(active)
                for i,sign in zip(ix,[1,-1,-1,1]):row[index[i]]+=sign
                eqs.append(row)
    basis=sp.Matrix(eqs).nullspace();columns=[]
    for v in basis:
        scale=sp.ilcm(*[x.q for x in v])
        columns.append([int(x*scale) for x in v])
    exponents=[[col[i] for col in columns] for i in range(len(active))]
    shift=[max(0,-min(row[j] for row in exponents)) for j in range(len(columns))]
    exponents=[[x+y for x,y in zip(row,shift)] for row in exponents]
    return active,exponents,eqs

def solve(task):
    m,s,timeout=task;active,exponents,eqs=parameterize(m,s)
    n=len(exponents[0]);t=[z3.Real('t'+str(k)) for k in range(n)]
    w=[z3.RealVal(0)]*16
    for i,exps in zip(active,exponents):
        v=z3.RealVal(1)
        for variable,e in zip(t,exps):
            for _ in range(e):v*=variable
        w[i]=z3.simplify(v)
    solver=z3.SolverFor('QF_NRA');solver.set(timeout=timeout,random_seed=17);solver.add(*[v>0 for v in t])
    dets=[]
    for ix,contexts in enumerate(TABLES):
        ds=[]
        for cells in contexts:
            q=[sum((w[i] for i in active if cell>>i&1),z3.RealVal(0)) for cell in cells]
            ds.append(z3.simplify(q[0]*q[3]-q[1]*q[2]))
        dets.append(ds)
        solver.add(z3.And(*[v==0 for v in ds]) if m>>ix&1 else z3.Or(*[v!=0 for v in ds]))
    start=time.time();status=solver.check()
    result=dict(mask=m,support=s,parameters=n,active_cells=active,monomial_exponents=exponents,
                status=str(status),seconds=round(time.time()-start,4),timeout_ms=timeout)
    if status==z3.sat:
        model=solver.model();vals=[z3.simplify(model.eval(v,model_completion=True)) for v in w]
        assert all(z3.is_true(z3.simplify(v>=0)) for v in vals)
        actual=0
        for ix,ds in enumerate(dets):
            truth=[z3.simplify(model.eval(v)==0) for v in ds]
            if all(z3.is_true(v) for v in truth):actual|=1<<ix
        assert actual==m
        result['witness']=dict(canonical_mask=m,ci=labels(m),exact_cell_expressions=[v.sexpr() for v in vals])
        if all(z3.is_rational_value(v) for v in vals):
            f=[F(v.numerator_as_long(),v.denominator_as_long()) for v in vals]
            den=math.lcm(*(v.denominator for v in f));ints=[int(v*den) for v in f];g=math.gcd(*ints);ints=[v//g for v in ints]
            assert ci_of_distribution(zip(STATES,ints))==m
            result['witness'].update(kind='rational',weights=ints,denominator=sum(ints))
        else:result['witness'].update(kind='algebraic')
    return result

def main():
    timeout=int(sys.argv[1]) if len(sys.argv)>1 else 15000
    r=json.loads((ROOT/'boundary_refinement.json').read_text());previous=json.loads((ROOT/'support_search.json').read_text())
    out=json.loads((ROOT/'toric_results.json').read_text()) if (ROOT/'toric_results.json').exists() else {}
    tasks=[]
    for m in r['unresolved']:
        seen={a['support']:a['status'] for a in previous[str(m)]['attempts']}
        for s in r['allowed_supports'][str(m)]:
            if seen.get(s)!='unsat' and out.get(str(m)+':'+str(s),{}).get('status') not in ('sat','unsat'):tasks.append((m,s,timeout))
    print('Toric jobs',len(tasks),flush=True)
    with ProcessPoolExecutor(max_workers=4) as pool:
        for fut in as_completed([pool.submit(solve,t) for t in tasks]):
            a=fut.result();out[str(a['mask'])+':'+str(a['support'])]=a
            (ROOT/'toric_results.json').write_text(json.dumps(out,indent=2)+'\n')
            print(a['mask'],a['support'],a['parameters'],a['status'],a['seconds'],flush=True)

if __name__=='__main__':main()
