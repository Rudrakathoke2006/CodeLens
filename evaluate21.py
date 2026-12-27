"""Versioned local transfer benchmark. Never execute source files from the test corpus."""
import json,tempfile,sqlite3,ast,sys
from pathlib import Path
from contextlib import closing
import evaluate19 as prior,live,rag,holdout18
TRANSFER={
'logging/handlers':[('RotatingFileHandler','Which class rolls over the log file when it gets too large?'),('TimedRotatingFileHandler','Which class rotates log files at regular time intervals?'),('SMTPHandler','Which handler class emails logging records?'),('QueueHandler','Which class forwards logging events to a queue?')],
'http/server':[('SimpleHTTPRequestHandler','Which class serves local files in response to HTTP requests?'),('ThreadingHTTPServer','Which server class handles HTTP connections with threads?'),('CGIHTTPRequestHandler','Which class can execute CGI scripts while serving web requests?')],
'concurrent/futures/_base':[('Future','Which class represents a computation that has yet to finish?'),('as_completed','Which function yields futures in completion order?'),('wait','Which function blocks until a set of futures finishes?')],
'contextlib':[('closing','Which class closes a resource on leaving a with block?'),('suppress','Which class ignores selected exceptions inside a context manager?'),('redirect_stdout','Which class sends standard output to another stream?'),('ExitStack','Which class manages a variable number of context managers?')],
'email/parser':[('BytesParser','Which class parses email messages from binary input?'),('HeaderParser','Which class parses just the headers of a text email?'),('BytesHeaderParser','Which class reads only the headers of a binary email?')],
'collections/__init__':[('Counter','Which class tallies repeated occurrences of elements?'),('ChainMap','Which class groups several dictionaries into one view?'),('namedtuple','Which function creates a tuple subclass with named fields?')]}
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
