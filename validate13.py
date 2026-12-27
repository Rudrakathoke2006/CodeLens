"""Reproducible synthetic validation. Never run student code or access real project history."""
import argparse,json,os,platform,sqlite3,subprocess,tempfile,time,statistics
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from pathlib import Path
from unittest.mock import patch
import activity,rag,live,maintenance

def workers(root,n=240):
    def submit(i):
        return activity.capture(root,'Claude',dict(hook_event_name='PostToolUse',session_id='test',
            tool_name='Read',tool_use_id=str(i% n)))
    start=time.perf_counter()
    with ThreadPoolExecutor(8) as pool:
        outcomes=list(pool.map(submit,range(n*2)))
    with closing(sqlite3.connect(activity.database(root))) as db:
        rows=db.execute('select count(*) from activity join telemetry on id=ident').fetchone()[0]
        assert rows==n and outcomes.count('duplicate')==n
    return dict(writers=8,submitted=n*2,stored=rows,duplicates=n,ms=round((time.perf_counter()-start)*1000))

def generation(generate,model):
    refs=[dict(ref='E1',snippet='[E1] account.py declares GET /balances')]
    results=[]
    for question in ['Which endpoint is declared?', 'Which source file declares it?', 'List the file and route.']:
        start=time.perf_counter()
        answer,inp,out,_=generate(model,question,refs)
        grade=rag.grade(answer,refs)
        results.append(dict(ms=round(1000*(time.perf_counter()-start)),input=inp,output=out,
            flags=not grade['passed'],text=answer[:500]))
    return results

def run(size,model):
    result=dict(platform=platform.system(),python=platform.python_version(),generated=time.strftime('%Y-%m-%d %H:%M UTC',time.gmtime()))
    with tempfile.TemporaryDirectory() as folder,patch.dict(os.environ,CODELENS_DATA=folder):
        root=Path(folder)/'synthetic'
        root.mkdir()
        for i in range(size):
            (root/f'service_{i}.py').write_text(f'def balance_{i}(account):\n    return account\n')
        times=[]
        for _ in range(3):
            start=time.perf_counter()
            data=json.loads(live.scan(root))
            times.append(round(1000*(time.perf_counter()-start)))
            assert len(data['files'])==size and not data['errors']
        result['scan']=dict(files=size,times=times,median=statistics.median(times))
        result['writes']=workers(root)
        db=activity.database(root)
        backup=Path(folder)/'backup.sqlite'
        maintenance.copy_verified(db,backup)
        maintenance.copy_verified(backup,Path(folder)/'restore.sqlite')
        with closing(sqlite3.connect(Path(folder)/'restore.sqlite')) as c:
            assert c.execute('select count(*) from activity').fetchone()[0]==result['writes']['stored']
            result['recovery']=maintenance.check(c)
    result['rank']=json.loads(subprocess.check_output(['node','eval_rank.cjs'],cwd=Path(__file__).parent))
    refs=[dict(ref='E1',snippet='[E1] account.py declares GET /balances')]
    probes=[('GET /balances [E1]',True),('account.py [E1]',True),('wrong.py [E1]',False),
        ('GET /transfer [E1]',False),('account.py [E9]',False),('GET /balances',False),
        ('account.py uses blockchain [E1]',False)]
    result['claims']=[dict(text=t,expected=y,accepted=rag.grade(t,refs)['passed']) for t,y in probes]
    events=['Edit payments.py','Read ledger.py','Read ledger.py','Edit payments.py']*25
    from collections import Counter
    short='\n'.join(f'{n} × {s}' for s,n in Counter(events).items())
    long='\n'.join(events)
    result['compression']=dict(before=len(long.encode()),after=len(short.encode()))
    result['generation']=None
    if model:
        chosen=rag.choose(rag.models(),rag.memory())
        if chosen not in ('extract','cloud'):
            result['generation']=generation(rag.generate,chosen)
            result['model']=chosen
            counts=[]
            for prompt in [long,short]:
                reply=rag.request('/api/generate',dict(model=chosen,prompt=prompt,stream=False,options=dict(num_predict=1,num_ctx=4096)))
                counts.append(reply.get('prompt_eval_count'))
            result['compression']['tokens']=counts
    return result

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--files',type=int,default=1000)
    parser.add_argument('--local-model',action='store_true')
    parser.add_argument('--output',default='validation.json')
    opts=parser.parse_args()
    if not 1<=opts.files<=10000:parser.error('Choose 1 to 10000 files')
    result=run(opts.files,opts.local_model)
    Path(opts.output).write_text(json.dumps(result,indent=2),encoding='utf8')
    print(result['scan'],result['writes'],result['compression'])
    print('Ranking matches',sum(x['pass'] for x in result['rank']),len(result['rank']),'Model measured',bool(result['generation']))
