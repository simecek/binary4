"""Binary implications valid with zero cells, with support-qualified guards."""
import sys,itertools as it,json
from pathlib import Path
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent/'binary_ci4'))
from catalogue import bit,labels,agrees_with_equal_variables
from search_supports import support_orbits,compatible
PERMS=list(it.permutations(range(4)))

def global_violation(m):
    for a,b,c,d in PERMS:
        def h(i,j,*K):return bool(m&bit(i,j,sum(1<<k for k in K)))
        def iso(v):return all(m&bit(v,k,K) for k in range(4) if k!=v for K in range(16) if not K&((1<<v)|(1<<k)))
        tests=[
            ('orthogonal_independent_pair',h(a,b,c,d) and h(a,b) and h(b,c) and h(c,d) and h(a,d),
             (h(a,d,c) and h(c,d,a)) or (h(b,c,d) and h(c,d,b))),
            ('residual_dimension',h(a,b,c,d) and h(a,b) and h(a,c) and h(a,d) and h(b,c) and h(b,d),iso(a) or iso(b)),
            ('switching_marginal_means',h(a,b,c,d) and h(a,b,c) and h(a,d) and h(b,d),
             (h(a,d,b) and h(b,d,a)) or h(c,d)),
            ('correlation_cycle_or_equal',h(a,b,c) and h(a,b,d) and h(a,c,d) and h(b,c,d),
             h(a,d) or h(b,d) or agrees_with_equal_variables(m,c,d)),
            ('marginal_stability_guard',h(a,b,d) and h(a,b,c,d) and
             ((h(a,c) and (h(a,d) or h(c,d))) or (h(b,c) and (h(b,d) or h(c,d)))),
             h(a,c,d) or h(b,c,d)),
        ]
        for name,prem,conclusion in tests:
            if prem and not conclusion:return dict(rule=name,variables=[a+1,b+1,c+1,d+1])
    return None

def full_margin(s,variables):
    return len({tuple((x>>(3-k))&1 for k in variables) for x in range(16) if s>>x&1})==1<<len(variables)

def full_slice(s,conditioned):
    return any(all(s>>x&1 for x in range(16) if ((x>>(3-conditioned))&1)==value) for value in (0,1))

def support_violation(m,s):
    for a,b,c,d in PERMS:
        def h(i,j,*K):return bool(m&bit(i,j,sum(1<<k for k in K)))
        if h(a,b,d) and h(a,b,c,d) and not(h(a,c,d) or h(b,c,d)):
            guards=((h(a,d,c) or h(b,d,c)) and full_margin(s,(c,d))) or \
                   (h(c,d,a) and full_margin(s,(a,d))) or \
                   (h(c,d,b) and full_margin(s,(b,d)))
            if guards:return 'conditional_stability_guard'
        if h(a,b,d) and h(a,b,c,d) and h(a,c,b) and not(h(a,c,d) or h(b,c,d) or h(b,c)):
            if full_margin(s,(b,c,d)):return 'switching_with_positive_BCD'
        if h(a,b,c,d) and h(a,d,b) and h(c,d,b) and not((h(b,c) and h(c,d) and h(b,c,d)) or h(a,b,c)):
            if full_margin(s,(b,d)) and full_margin(s,(c,d)):return 'compatible_conditional_means'
        if h(a,d,b,c) and h(b,c,a,d) and h(a,b) and h(a,c) and not(h(a,b,c) and h(a,c,b)):
            if full_slice(s,d):return 'positive_slice_logistic_composition'
    return None

def main():
    base=json.loads((ROOT/'support_bounds.json').read_text())
    positive=set(json.loads((ROOT.parent/'positive_binary_ci_preprint/classification_audit.json').read_text())['survivors'])
    old={x['canonical_mask'] for x in json.loads((ROOT.parent/'binary_ci4/all_verified.json').read_text())}
    search=json.loads((ROOT/'support_search.json').read_text())
    toric=json.loads((ROOT/'toric_results.json').read_text()) if (ROOT/'toric_results.json').exists() else {}
    known=positive|old|{int(m) for m,v in search.items() if v['status']=='sat'}
    orbits=support_orbits();allowed={};excluded={};survivors=[];solver_excluded=[]
    for m in base['survivors']:
        v=global_violation(m)
        if v:excluded[str(m)]=v;continue
        if m in positive:survivors.append(m);continue
        candidates=[s for s,sig in orbits if compatible(m,sig)]
        remaining=[s for s in candidates if not support_violation(m,s)]
        if not remaining:
            excluded[str(m)]=dict(rule='support_qualified_implications',supports=candidates);continue
        allowed[str(m)]=remaining
        prev={a['support']:a['status'] for a in search.get(str(m),{}).get('attempts',[])}
        for s in remaining:
            tr=toric.get(str(m)+':'+str(s),{})
            if tr.get('status') in ('sat','unsat'):prev[s]=tr['status']
        if all(prev.get(s)=='unsat' for s in remaining):solver_excluded.append(m)
        else:survivors.append(m)
    assert known<=set(survivors),known-set(survivors)
    result=dict(lower=len(known),upper=len(survivors),analytic_upper=len(base['survivors'])-len(excluded),
                exclusions=excluded,solver_excluded=solver_excluded,survivors=survivors,
                unresolved=sorted(set(survivors)-known),allowed_supports=allowed)
    (ROOT/'boundary_refinement.json').write_text(json.dumps(result,indent=2)+'\n')
    print('Bounds',len(known),len(survivors),'analytic upper',result['analytic_upper'],flush=True)
    print('Unresolved',result['unresolved'],flush=True)
    print('Remaining unknown support jobs',sum(sum(next((a['status'] for a in search.get(str(m),{}).get('attempts',[]) if a['support']==s),'unknown')=='unknown' for s in allowed[str(m)]) for m in result['unresolved']),flush=True)

if __name__=='__main__':main()
