"""Exact, standard-library verification of a bridge joining two 296 cores."""
from fractions import Fraction as F
from itertools import combinations, product
from pathlib import Path
from math import lcm, gcd
import json

CORE = [
    [1,F(1,10),F(3,40),0],
    [F(1,10),1,F(3,4),F(2,9)],
    [F(3,40),F(3,4),1,F(3,4)],
    [0,F(2,9),F(3,4),1],
]
CORE_WEIGHTS = [9,9,3,3,1,9,27,3,54,6,2,18,6,6,18,18]
S,T = 3,0


def det(matrix):
    a=[list(map(F,row)) for row in matrix];ans=F(1)
    for k in range(len(a)):
        r=next((r for r in range(k,len(a)) if a[r][k]),None)
        if r is None:return F(0)
        if r!=k:a[r],a[k]=a[k],a[r];ans=-ans
        pivot=a[k][k];ans*=pivot
        for r in range(k+1,len(a)):
            f=a[r][k]/pivot
            for j in range(k+1,len(a)):a[r][j]-=f*a[k][j]
    return ans


def gaussian_ci(matrix,i,j,K):
    return det([[matrix[r][c] for c in [j]+list(K)] for r in [i]+list(K)])==0


def statements(n):
    for i,j in combinations(range(n),2):
        for K in range(1<<n):
            if not K&((1<<i)|(1<<j)):
                yield i,j,tuple(k for k in range(n) if K>>k&1)


def core_ci(i,j,K):
    return gaussian_ci(CORE,i,j,K)


def endpoint_separated(i,s,K):
    if s in K:return True
    if i==s:return False
    return core_ci(i,s,K)


def generic_ci(i,j,K):
    ku=tuple(k for k in K if k<4)
    kv=tuple(k-4 for k in K if k>=4)
    if i<4<=j:
        return endpoint_separated(i,S,ku) or endpoint_separated(j-4,T,kv)
    if i>=4:
        i,j=i-4,j-4
        local,external,anchor,other=kv,ku,T,S
    else:
        local,external,anchor,other=ku,kv,S,T
    base=core_ci(i,j,local)
    if anchor in (i,j) or anchor in local:return base
    informative=any(CORE[other][k]!=0 for k in external)
    return base and (not informative or core_ci(i,j,tuple(sorted(local+(anchor,)))))


def binary_ci_checks(weights,n):
    states=list(product((0,1),repeat=n));out=[];contexts_checked=0
    for i,j,K in statements(n):
        tables={}
        for x,w in zip(states,weights):
            key=tuple(x[k] for k in K)
            tab=tables.setdefault(key,[0,0,0,0]);tab[2*x[i]+x[j]]+=w
        ds=[v[0]*v[3]-v[1]*v[2] for v in tables.values()]
        contexts_checked+=len(ds)
        out.append(not any(ds))
    return out,contexts_checked


def main():
    # Check the core without relying on any external catalogue.
    core_statements=list(statements(4))
    gc=[core_ci(i,j,K) for i,j,K in core_statements]
    bc,_=binary_ci_checks(CORE_WEIGHTS,4)
    assert gc==bc
    assert [s for s,v in zip(core_statements,gc) if v]==[(0,1,(2,3)),(0,2,(1,)),(0,3,())]
    st=list(statements(8));expected=[generic_ci(i,j,K) for i,j,K in st]

    for denominator in range(10,100):
        lam=F(1,denominator)
        cross=[[lam*CORE[i][S]*CORE[T][j] for j in range(4)] for i in range(4)]
        sigma=[CORE[i]+cross[i] for i in range(4)]
        sigma += [[cross[j][i] for j in range(4)]+CORE[i] for i in range(4)]
        actual=[gaussian_ci(sigma,i,j,K) for i,j,K in st]
        if actual==expected:break
    else:raise AssertionError('No Gaussian parameter found in this bounded trial list')
    leading=[det([row[:k] for row in sigma[:k]]) for k in range(1,9)]
    assert all(v>0 for v in leading)

    states=list(product((0,1),repeat=4));total=sum(CORE_WEIGHTS)
    mu_s=F(sum(w*x[S] for x,w in zip(states,CORE_WEIGHTS)),total)
    mu_t=F(sum(w*x[T] for x,w in zip(states,CORE_WEIGHTS)),total)
    for denominator in range(10,100):
        eps=F(1,denominator)
        ws=[wx*wy*(1+eps*(x[S]-mu_s)*(y[T]-mu_t))
            for x,wx in zip(states,CORE_WEIGHTS) for y,wy in zip(states,CORE_WEIGHTS)]
        scale=lcm(*(v.denominator for v in ws));weights=[int(v*scale) for v in ws]
        factor=gcd(*weights);weights=[v//factor for v in weights]
        assert min(weights)>0
        binary,count=binary_ci_checks(weights,8)
        if binary==expected:break
    else:raise AssertionError('No binary parameter found in this bounded trial list')

    result=dict(description='Two asymmetric type-296 cores, joined at D1--A2',
                variables=['A1','B1','C1','D1','A2','B2','C2','D2'],
                gaussian_coupling=str(lam),binary_coupling=str(eps),
                covariance=[[str(v) for v in row] for row in sigma],
                leading_principal_minors=list(map(str,leading)),
                binary_weights=weights,binary_weight_sum=sum(weights),
                binary_anchor_means=[str(mu_s),str(mu_t)],
                elementary_statements_checked=len(st),binary_context_determinants_checked=count,
                true_elementary_cis=sum(expected),gaussian_binary_and_generic_rule_agree=True,
                true_statements=[dict(i=i+1,j=j+1,conditioning=[k+1 for k in K])
                                 for (i,j,K),v in zip(st,expected) if v])
    Path(__file__).with_name('bridge_example_certificate.json').write_text(json.dumps(result,indent=2)+'\n')
    print('Gaussian lambda:',lam,'binary epsilon:',eps)
    print('Gaussian PD verified; binary cells:',len(weights),'minimum weight:',min(weights))
    print('All',len(st),'elementary CI truth values agree with the bridge rule.')
    print('Binary context determinants checked:',count,'; true CIs:',sum(expected))


if __name__=='__main__':main()
