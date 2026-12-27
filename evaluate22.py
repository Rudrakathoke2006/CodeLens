"""Versioned local transfer benchmark. Never execute source files from the test corpus."""
import json,tempfile,sqlite3,ast,sys
from pathlib import Path
from contextlib import closing
import evaluate19 as prior,live,rag,holdout18
TRANSFER={
'argparse':[('ArgumentParser','I need a class to parse command line options and positional arguments.'),('FileType','What converts a command line argument into an open file?'),('Namespace','Which object stores parsed argument attributes?'),('HelpFormatter','Find the class that formats command-line help output.')],
'json/__init__':[('dumps','Turn a Python object into a JSON string.'),('dump','Serialize an object as JSON to a writable file.'),('loads','Parse a JSON string into a Python object.'),('load','Read a JSON document from an open file and deserialize it.')],
'shlex':[('split','Break a shell command into a list of arguments.'),('quote','Escape one string so it is safe to pass as a single shell token.'),('join','What combines a sequence of shell arguments into a quoted command?')],
'subprocess':[('Popen','What class runs a child process and exposes its streams?'),('check_output','Run a command and return the output, raising an error on failure.'),('TimeoutExpired','Which exception reports a child process exceeding the time limit?'),('CompletedProcess','Find the object representing a process that already finished.')],
'uuid':[('uuid4','Generate a random UUID.'),('uuid1','Build a UUID using a timestamp and network address.'),('UUID','What class represents an immutable universal identifier?')],
'html/__init__':[('escape','Convert ampersands and angle brackets into HTML entities.'),('unescape','Turn HTML character references back into Unicode text.')],
'functools':[('cached_property','Find a descriptor that stores a computed property on its first access.'),('lru_cache','How do I memoize calls with a least recently used eviction policy?'),('singledispatch','Which decorator picks an implementation by the type of the first argument?'),('wraps','What decorator copies metadata from the original function to a wrapper?')]}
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
