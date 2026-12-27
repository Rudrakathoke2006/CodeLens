"""Versioned local transfer benchmark. Never execute source files from the test corpus."""
import json,tempfile,sqlite3,ast,sys
from pathlib import Path
from contextlib import closing
import evaluate19 as prior,live,rag,holdout18
TRANSFER={
'copy':[('copy','Make a shallow duplicate of an object.'),('deepcopy','Recursively duplicate an object including nested values.')],
'pickle':[('UnpicklingError','Which exception reports a failure to load a serialized object?'),('PicklingError','Which exception signals a failure to serialize an object?')],
'traceback':[('print_exc','Display the current exception on standard error.'),('format_stack','Get a list of strings representing the current call stack.'),('extract_tb','What extracts the frames from a traceback object?')],
'weakref':[('WeakValueDictionary','Which mapping releases an entry when its value is garbage collected?'),('WeakKeyDictionary','Which mapping keeps only weak references to its keys?'),('finalize','Arrange a callback when an object is collected.')],
'string':[('Template','Which class implements dollar sign substitutions in text?'),('Formatter','Which class supports custom formatting using braces?'),('capwords','Capitalize each word in a string.')],
'platform':[('processor','Get the actual processor name.'),('machine','Report the hardware architecture of this computer.'),('python_version','What returns the Python version as a string?'),('system','Find the name of the operating system.')]}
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
