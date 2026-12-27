"""Independent exact decision check; unknown and timeout never count as exclusions."""
import concurrent.futures,hashlib,json,time
from pathlib import Path
import cvc5
OUT=Path(__file__).resolve().parent

def check(case):
    started=time.monotonic()
    result=dict(case,solver='cvc5',solver_version=cvc5.Solver().getVersion().decode(),timeout_ms=60000,options={'nl-ext':'none','nl-cov':'true'})
    try:
        raw=(OUT/'queries'/case['query']).read_bytes()
        assert hashlib.sha256(raw).hexdigest()==case['query_sha256']
        slv=cvc5.Solver();slv.setLogic('QF_NRA');slv.setOption('tlimit-per','60000');slv.setOption('nl-ext','none')
        parser=cvc5.InputParser(slv)
        # The terminal check-sat is executed below so its result is structured.
        source=raw.decode();assert source.rstrip().endswith('(check-sat)')
        source=source.rstrip()[:-len('(check-sat)')]
        parser.setStringInput(cvc5.InputLanguage.SMT_LIB_2_6,source,case['query'])
        sm=parser.getSymbolManager()
        while True:
            cmd=parser.nextCommand()
            if cmd.isNull():break
            cmd.invoke(slv,sm)
        answer=slv.checkSat();result['status']=str(answer)
        if answer.isUnknown():result['unknown_explanation']=str(answer.getUnknownExplanation())
    except Exception as exc:result.update(status='error',error=str(exc))
    result['seconds']=round(time.monotonic()-started,5)
    return result

if __name__=='__main__':
    cases=json.loads((OUT/'manifest.json').read_text())['cases']
    # Small cases first permit broad coverage during the bounded exploratory run.
    cases.sort(key=lambda c:((OUT/'queries'/c['query']).stat().st_size,c['mask'],c['support']))
    started=time.monotonic();results=[]
    with (OUT/'results.jsonl').open('w') as stream,concurrent.futures.ProcessPoolExecutor(max_workers=4) as pool:
        futures=[pool.submit(check,c) for c in cases]
        for future in concurrent.futures.as_completed(futures):
            result=future.result();results.append(result);stream.write(json.dumps(result)+'\n');stream.flush()
            if len(results)%50==0 or result['status']!='unsat':print(len(results),result['mask'],result['support'],result['status'],round(time.monotonic()-started,1),flush=True)
    counts={s:sum(c['status']==s for c in results) for s in sorted({c['status'] for c in results})}
    summary=dict(solver='cvc5',version=cvc5.Solver().getVersion().decode(),expected_cases=475,completed_cases=len(results),status_counts=counts,seconds=round(time.monotonic()-started,2),all_independently_unsat=len(results)==475 and counts.get('unsat')==475)
    (OUT/'summary.json').write_text(json.dumps(summary,indent=2)+'\n');print(summary,flush=True)
