"""Enumerate all ancestral mixed graphs on four vertices; standard library."""
import sys, json, itertools as it
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'four_variable'))
from ci_utils import STATEMENTS, canonical, labels

PAIRS=list(it.combinations(range(4),2))
# 0 absent, 1 i -> j, 2 i <- j, 3 i <-> j, 4 i -- j
ENDPOINTS={1:(0,1),2:(1,0),3:(1,1),4:(0,0)}

def model(types):
    arrow={};adj=[set() for _ in range(4)];desc=[set() for _ in range(4)]
    for (i,j),t in zip(PAIRS,types):
        if not t:continue
        a,b=ENDPOINTS[t]
        arrow[i,j]=a;arrow[j,i]=b
        adj[i].add(j);adj[j].add(i)
        if t==1:desc[i].add(j)
        if t==2:desc[j].add(i)
    for k in range(4):
        for i in range(4):
            if k in desc[i]:desc[i]|=desc[k]
    if any(i in desc[i] for i in range(4)):return None
    for (i,j),t in zip(PAIRS,types):
        if not t:continue
        if arrow[i,j] and j in desc[i]:return None
        if arrow[j,i] and i in desc[j]:return None
        if t==4 and (any(arrow[i,k] for k in adj[i]) or any(arrow[j,k] for k in adj[j])):return None
    mask=0
    for ix,(i,j,K) in enumerate(STATEMENTS):
        ks={k for k in range(4) if K>>k&1}
        ancestors=ks|{v for v in range(4) if desc[v]&ks}
        connected=False
        rest=[k for k in range(4) if k not in (i,j)]
        for n in range(3):
            for middle in it.permutations(rest,n):
                path=(i,)+middle+(j,)
                if not all(v in adj[u] for u,v in zip(path,path[1:])):continue
                if all((v in ancestors if arrow[v,u] and arrow[v,w] else v not in ks)
                       for u,v,w in zip(path,path[1:],path[2:])):
                    connected=True;break
            if connected:break
        if not connected:mask|=1<<ix
    return mask

def canonical_dag_mask(types):
    """Independent check through hidden parents and conditioned child nodes."""
    parents=[set() for _ in range(4)];selection=set()
    for (i,j),t in zip(PAIRS,types):
        if t==1:parents[j].add(i)
        if t==2:parents[i].add(j)
        if t==3:
            latent=len(parents);parents.append(set())
            parents[i].add(latent);parents[j].add(latent)
        if t==4:
            selection.add(len(parents));parents.append({i,j})
    mask=0
    for ix,(i,j,K) in enumerate(STATEMENTS):
        conditioned=selection|{k for k in range(4) if K>>k&1}
        ancestral={i,j}|conditioned
        while True:
            expanded=ancestral|set().union(*(parents[v] for v in ancestral))
            if expanded==ancestral:break
            ancestral=expanded
        adj={v:set() for v in ancestral}
        for v in ancestral:
            for u in parents[v]:adj[v].add(u);adj[u].add(v)
            for u,w in it.combinations(parents[v],2):adj[u].add(w);adj[w].add(u)
        reached={i};frontier=[i]
        while frontier:
            v=frontier.pop()
            for u in adj[v]-conditioned-reached:reached.add(u);frontier.append(u)
        if j not in reached:mask|=1<<ix
    return mask

def main():
    classes={};count=0;labeled=set();dag=set();ug=set();bg=set()
    for types in it.product(range(5),repeat=6):
        m=model(types)
        if m is None:continue
        assert m==canonical_dag_mask(types),types
        count+=1;labeled.add(m);c=canonical(m)
        classes.setdefault(c,dict(labeled_mask=m,edges=[dict(i=i+1,j=j+1,type=t) for (i,j),t in zip(PAIRS,types) if t]))
        if all(t in (0,1,2) for t in types):dag.add(c)
        if all(t in (0,4) for t in types):ug.add(c)
        if all(t in (0,3) for t in types):bg.add(c)
    source=json.loads((Path(__file__).resolve().parents[1]/'four_variable/gaussian_binary_ci4_rational_representations.json').read_text())
    gaussian={x['canonical_mask'] for x in source['types']}
    assert set(classes)<=gaussian
    result=dict(ancestral_graphs=count,labeled_ci_models=len(labeled),types=len(classes),
                all_m_separation_results_match_canonical_dag_d_separation=True,
                dag_types=len(dag),undirected_types=len(ug),bidirected_types=len(bg),
                gaussian_types=len(gaussian),missing=[dict(mask=m,ci=labels(m)) for m in sorted(gaussian-set(classes))],
                representatives=[dict(canonical_mask=m,canonical_ci=labels(m),**v) for m,v in sorted(classes.items())])
    Path(__file__).with_name('ancestral4_coverage.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:v for k,v in result.items() if k!='representatives'},indent=2))

if __name__=='__main__':main()
