"""Evaluate returned facts against manually labeled targets on the demo."""
import os,json,tempfile,sqlite3
os.environ['HF_HUB_OFFLINE']='1'
from contextlib import closing
from pathlib import Path
import rag,live,grounded15
cases=[
 ('Where is PostgreSQL used?','account.py',['psycopg']),
 ('Which SQL tables exist?','schema.sql',['table accounts','table customers','table transfers']),
 ('Where is create_payment?','payments.py',['create_payment']),
 ('Which endpoint handles /balances?','Accounts.java',['GET /balances']),
 ('Which route handles /payments?','payments.py',['POST /payments']),
 ('Where is verify_user defined?','payments.py',['verify_user']),
 ('Where is Redis used?','account.py',['redis']),
 ('Which source imports JWT?','account.py',['jwt']),
 ('Which route serves /accounts/{id}?','account.py',['GET /accounts/{id}']),
 ('Which SQL table contains account_id?','schema.sql',['table transfers','account_id'])]
def run():
    report=[]
    with tempfile.TemporaryDirectory() as tmp:
        path=Path(tmp)/'eval.sqlite'
        with closing(sqlite3.connect(path)) as db:live.record(db,live.HERE/'demo')
        assistant=rag.Assistant(path)
        for q,file,terms in cases:
            a=assistant.run(dict(scan=1,mode='minilm',model=grounded15.NAME,q=q))
            response=a['answer']
            exact=all(line in [r['snippet'] for r in a['refs']] for line in response.splitlines())
            ok=a['provider']==grounded15.NAME and a['mode']=='minilm' and exact and file+':' in response and all(t.lower() in response.lower() for t in terms)
            report.append(dict(query=q,expected=file,terms=terms,answer=response,provider=a['provider'],passed=ok))
            print(ok,q,response[:90],flush=True)
    return report
if __name__=='__main__':
    rows=run()
    Path('accuracy15.json').write_text(json.dumps(rows,indent=2),encoding='utf8')
    print('Correct',sum(x['passed'] for x in rows),'of',len(rows))
