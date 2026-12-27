"""Write the 475 solver inputs: the direct encodings, and the monomial encodings captured before solving."""
import ast,hashlib,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
OUT=Path(__file__).resolve().parent
SRC=ROOT/'code/classification/general_binary_ci4'
sys.path.insert(0,str(SRC))
import toric_search
from search_supports import encode
source=(SRC/'toric_search.py').read_text()
module=ast.parse(source)
fn=next(x for x in module.body if isinstance(x,ast.FunctionDef) and x.name=='solve')
cut=next(i for i,x in enumerate(fn.body) if isinstance(x,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='start' for t in x.targets))
fn.body=fn.body[:cut]+ast.parse("return solver.sexpr() + '\\n(check-sat)\\n'").body
fn.name='capture_query'
ns=vars(toric_search).copy()
exec(compile(ast.fix_missing_locations(ast.Module(body=[fn],type_ignores=[])),'capture_query','exec'),ns)
audit=SRC/'infeasibility_audit.json'
cases=json.loads(audit.read_text())['cases']
assert len(cases)==475 and len({(c['mask'],c['support']) for c in cases})==475
(OUT/'queries').mkdir(exist_ok=True)
manifest=[]
for c in cases:
    name=f"{c['mask']}_{c['support']}.smt2"
    if c['method']=='direct':
        q=(encode(c['mask'],c['support'],10000)[0].sexpr()+'\n(check-sat)\n').encode()
        assert hashlib.sha256(q).hexdigest()==c['query_sha256']
    else:q=ns['capture_query']((c['mask'],c['support'],60000)).encode()
    (OUT/'queries'/name).write_bytes(q)
    manifest.append(dict(mask=c['mask'],support=c['support'],method=c['method'],query=name,query_sha256=hashlib.sha256(q).hexdigest()))
(OUT/'manifest.json').write_text(json.dumps(dict(cases=manifest,total_cases=len(manifest),source_audit=str(audit.relative_to(ROOT)),source_audit_sha256=hashlib.sha256(audit.read_bytes()).hexdigest(),toric_encoder_sha256=hashlib.sha256(source.encode()).hexdigest()),indent=2)+'\n')
print('Prepared',len(manifest),'exact queries')
