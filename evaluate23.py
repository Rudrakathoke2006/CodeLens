"""Versioned local transfer benchmark. Never execute source files from the test corpus."""
import json,tempfile,sqlite3,ast,sys
from pathlib import Path
from contextlib import closing
import evaluate19 as prior,live,rag,holdout18
TRANSFER={
'logging/__init__':[('FileHandler','Send log entries to a disk file.'),('StreamHandler','Write logging records to a stream.'),('NullHandler','Which class silently discards log messages?'),('getLogger','Retrieve a logger by its name.')],
'threading':[('Timer','Execute a callback after a specified delay.'),('Barrier','Synchronize threads until a fixed number arrive.'),('Event','Which class lets one thread signal other threads with a flag?'),('BoundedSemaphore','Which semaphore raises an error when released too many times?')],
'socketserver':[('TCPServer','Which class handles requests over TCP?'),('UDPServer','Which class serves UDP datagrams?'),('ThreadingMixIn','Handle each incoming request on a separate thread.')],
'unittest/suite':[('TestSuite','Which class groups multiple tests for running together?')],
'asyncio/tasks':[('sleep','Pause a coroutine for a given number of seconds.'),('gather','Collect multiple coroutine results into one future.'),('shield','Protect an awaitable from cancellation.'),('current_task','Get the task currently running in the event loop.')],
'textwrap':[('dedent','Remove the shared leading indentation from multiline text.'),('indent','Add a prefix to selected lines of text.'),('shorten','Truncate a sentence to fit a width and append a placeholder.'),('fill','Wrap a paragraph and return one string instead of a list.')]}
def run(mode):
    rows=[]
    hashes={}
    with tempfile.TemporaryDirectory() as tmp:
        root=Path(tmp)
        for mod,cases in TRANSFER.items():
            src=prior.source(mod)
            hashes[mod]=holdout18.digest(src)
            filename=mod+'.py'
            (root/filename).parent.mkdir(parents=True,exist_ok=True)
            (root/filename).write_bytes(src)
            nodes={n.name:n.lineno for n in ast.parse(src).body if hasattr(n,'name')}
            for symbol,q in cases:rows.append(dict(name=symbol,path=filename,line=nodes[symbol],q=q))
        store=root/'store.sqlite'
        with closing(sqlite3.connect(store)) as db:live.record(db,root)
        a=rag.Assistant(store)
        for r in rows:
            result=a.run(dict(q=r['q'],scan=1,mode=mode))
            first=result['answer'].splitlines()[0]
            ref=next((v for v in result['refs'] if '['+v['ref']+']' in first),None)
            r.update(hit=bool(ref and ref['path']==r['path'] and ref['line']==r['line'] and ref['text']=='Declares '+r['name']),provider=result['provider'],returned=ref and [ref['path'],ref['line']])
    return dict(rows=rows,sources=hashes,python=sys.version.split()[0])
if __name__=='__main__':
    out=Path(sys.argv[1])
    if out.exists():raise SystemExit('Choose a new output path')
    data={mode:run(mode) for mode in ('local','minilm')}
    out.write_text(json.dumps(data,indent=2),encoding='utf8')
    print({mode:sum(x['hit'] for x in result['rows']) for mode,result in data.items()})
