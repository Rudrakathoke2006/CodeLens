import os, tempfile, json
from live import HERE, launch
os.environ['HF_HUB_OFFLINE']='1'
with tempfile.TemporaryDirectory() as folder:
    os.environ['CODELENS_DATA']=folder
    server,db=launch(HERE/'demo',0)
    try:
        report={}
        for mode in ['local','minilm']:
            data=server.assistant.run(dict(scan=1,action='benchmark',mode=mode,q='Where is PostgreSQL used?'))
            run=data['runs'][0]
            report[mode]=dict(actual=run['mode'],alerts=run['alerts'],times=[r['ms'] for r in data['runs']],
                              median=data['median'],answer=run['answer'])
            probes=[('Where is PostgreSQL used?','account.py'),('Which SQL tables exist?','schema.sql'),('Where is create_payment?','payments.py'),('Which endpoint handles /balances?','Accounts.java')]
            hits=[]
            for query,expected in probes:
                ans=server.assistant.run(dict(scan=1,mode=mode,q=query))
                hits.append(dict(question=query,expected=expected,actual=ans['mode'],top3=[d['path'] for d in ans['refs'][:3]]))
            report[mode]['hit_at_3']=sum(h['expected'] in h['top3'] for h in hits)/len(hits)
            report[mode]['cases']=hits
        print(json.dumps(report,indent=2))
        (HERE/'benchmark-example.json').write_text(json.dumps(report,indent=2),encoding='utf8')
    finally:
        server.shutdown()
        server.server_close()
        db.close()
