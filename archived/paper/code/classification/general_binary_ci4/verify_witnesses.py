"""Verify every weight, all 54 determinants, and all canonical masks exactly."""
import sys,json,itertools as it
from pathlib import Path
from fractions import Fraction as F
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent/'binary_ci4/deps'))
sys.path.insert(0,str(ROOT.parent/'positive_binary_ci_preprint'))
from verify_representations import ci_checks,canonical,labels,validate_generator
from boundary_rules import global_violation,support_violation
from search_supports import compatible
from support_bounds import signature

def main():
    data=json.loads((ROOT/'general_binary_ci4_representations.json').read_text());seen=set();records=[]
    for row in data['types']:
        rep=row['representation'];m=row['canonical_mask']
        if rep['encoding']=='rational_weights':
            w=[F(x) for x in rep['weights']]
            assert min(w)>=0 and sum(w)>0 and sum(w)==F(rep['weight_sum'])
            actual,checks=ci_checks(w,lambda v:v==0)
            support=sum(1<<i for i,v in enumerate(w) if v)
        else:
            import z3
            roots={}
            for name,g in rep['algebraic_numbers'].items():
                validate_generator(g)
                terms=[]
                for i,c in enumerate(g['polynomial_coefficients_ascending']):
                    if F(c)==0:continue
                    coeff=z3.RealVal(c).sexpr()
                    terms.append(coeff if i==0 else f'(* {coeff} x)' if i==1 else f'(* {coeff} (^ x {i}))')
                expr='(root-obj (+ '+' '.join(terms)+') '+str(g['real_root_index_one_based'])+')'
                v=z3.simplify(z3.parse_smt2_string('(declare-const v Real) (assert (= v '+expr+'))')[0].arg(1))
                lo,hi=g['isolating_interval'];assert z3.is_true(z3.simplify(v>z3.RealVal(lo))) and z3.is_true(z3.simplify(v<z3.RealVal(hi)))
                roots[name]=v
            w=[z3.RealVal(v) if isinstance(v,str) else roots[v['root']] for v in rep['weights']]
            assert all(z3.is_true(z3.simplify(v>=0)) for v in w) and z3.is_true(z3.simplify(sum(w)>0))
            def zero(v):
                truth=z3.simplify(v==0);assert z3.is_true(truth) or z3.is_false(truth)
                return z3.is_true(truth)
            actual,checks=ci_checks(w,zero)
            support=sum(1<<i for i,v in enumerate(w) if not zero(v))
        assert len(w)==16 and actual==m==canonical(m) and m not in seen
        assert labels(m)==row['ci_labels'];seen.add(m)
        assert global_violation(m) is None
        assert compatible(m,signature(support))
        assert support_violation(m,support) is None
        records.append(dict(canonical_mask=m,support=support,ci_checks=checks))
    assert len(seen)==275
    upper=json.loads((ROOT/'boundary_refinement.json').read_text())
    assert seen==set(upper['survivors']) and not upper['unresolved']
    result=dict(verified_types=275,all_weights_nonnegative=True,all_complete_ci_masks_verified=True,
                context_determinants_checked=275*54,upper_and_lower_masks_equal=True,records=records)
    (ROOT/'witness_verification.json').write_text(json.dumps(result,indent=2)+'\n')
    print('Verified 275 exact representations, 14850 context determinants; masks equal the upper-bound survivors.',flush=True)

if __name__=='__main__':main()
