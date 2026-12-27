import os,json,statistics,tempfile,sqlite3
os.environ['HF_HUB_OFFLINE']='1'
from pathlib import Path
from contextlib import closing
import live,rag,local14,validate13
def evaluate():
    tok,_=local14.load()
    results=validate13.generation(local14.generate,local14.NAME)
    raw='\n'.join(['Edit payments.py','Read ledger.py','Read ledger.py','Edit payments.py']*25)
    grouped='50 × Edit payments.py\n50 × Read ledger.py'
    tokens=[len(tok.encode(s,add_special_tokens=False)) for s in [raw,grouped]]
    checks=[]
    with tempfile.TemporaryDirectory() as tmp:
        dbfile=Path(tmp)/'tmp.sqlite'
        with closing(sqlite3.connect(dbfile)) as db:
            live.record(db,live.HERE/'demo')
        assistant=rag.Assistant(dbfile)
        for q,expected in [('Where is PostgreSQL used?','account.py'),('Which SQL tables exist?','schema.sql'),('Where is create_payment?','payments.py'),('Which endpoint handles /balances?','Accounts.java')]:
            res=assistant.run(dict(scan=1,mode='minilm',model=local14.NAME,q=q))
            assert res['mode']=='minilm' and res['output'],res['alerts']
            checks.append(dict(query=q,expected=expected,hit=expected in [f['path'] for f in res['refs'][:3]],engine=res['provider'],output=res['output']))
    return dict(generation=results,model=local14.NAME,tokens=tokens,retrieval=checks)
if __name__=='__main__':
    report=evaluate()
    Path('ai-results.json').write_text(json.dumps(report,indent=2),encoding='utf8')
    print(report)
