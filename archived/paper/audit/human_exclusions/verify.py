"""Independently verify three human-readable residual support exclusions.

No classification modules, TABLES, SMT queries or solver are imported.
All determinants are rederived by enumeration in explore.equations.
"""
import json
from pathlib import Path
import sympy as sp
from explore import CI, ST, name, equations
ROOT=Path(__file__).resolve().parents[2]
latest=json.loads((ROOT/'audit/latest-full.json').read_text())
work=ROOT/'audit'/Path(latest['work_directory']).name/'fresh_reports/classification/general_binary_ci4'
if not work.exists():work=ROOT/'code/classification/general_binary_ci4'
audit=json.loads((work/'infeasibility_audit.json').read_text())
boundary=json.loads((work/'boundary_refinement.json').read_text())
rows=[]
for mask,support in [(35081,4678),(206,4409),(2457,5654)]:
    case=next(x for x in audit['cases'] if (x['mask'],x['support'])==(mask,support))
    assert case['status']=='unsat'
    assert mask in boundary['solver_excluded']
    assert support in boundary['allowed_supports'][str(mask)]
    active,v,ds=equations(support)
    determinants={name(ci):d for ci,d in zip(CI,ds)}
    required=[name(ci) for k,ci in enumerate(CI) if mask>>k&1]
    if mask==35081:
        a,b,c,d,e=v
        f=determinants['AB|'][0];g=determinants['AD|'][0]
        assert 'AB|' in required and 'AD|' in required
        assert sp.expand(f+g-b*(d+e))==0
        identity='Delta_AB + Delta_AD = b(d+e) > 0'
    elif mask==206:
        a,b,c,d,e,f=v
        q=determinants['AB|C'][0];r=determinants['AB|D'][0]
        assert 'AB|C' in required and 'AB|D' in required
        assert sp.expand(r-q-d*e)==0
        identity='Delta_AB_given_D0 - Delta_AB_given_C0 = de > 0'
    else:
        a,b,c,d,e,f=v
        q=determinants['AB|'][0];r=determinants['AD|'][0]
        h=determinants['AB|C']
        assert 'AB|' in required and 'AD|' in required and 'AB|C' not in required
        assert h==[a*f-c*d,0]
        assert sp.expand((a+b+c)*h[0]-a*q+c*r)==0
        identity='(a+b+c) Delta_AB_given_C0 = a Delta_AB - c Delta_AD; Delta_AB_given_C1 = 0'
    rows.append({'mask':mask,'support':support,'required_ci':required,
                 'states':[''.join(map(str,ST[k])) for k in active],
                 'weight_names':list('abcdef'[:len(active)]),
                 'identity':identity,'identity_verified':True,
                 'is_required_residual_query':True,
                 'original_audit_status':case['status']})
result={'method':'Independent state enumeration and exact polynomial expansion; no SMT solver or original determinant tables',
        'source_audit':str(work/'infeasibility_audit.json'), 'cases':rows,'verified':True}
out=Path(__file__).with_name('verified.json')
out.write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result,indent=2))
