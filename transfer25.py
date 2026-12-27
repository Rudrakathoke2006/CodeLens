"""Versioned local transfer benchmark. Never execute source files from the test corpus."""
import json,tempfile,sqlite3,ast,sys
from pathlib import Path
from contextlib import closing
import evaluate19 as prior,live,rag,holdout18
TRANSFER={
'dataclasses':[('asdict','Turn a data class instance into a dictionary.'),('astuple','Convert a data class into a tuple.'),('replace','Make a copy of a dataclass with some fields changed.'),('fields','Which helper lists the fields of a dataclass?')],
'csv':[('DictReader','Which class reads CSV rows into dictionaries?'),('DictWriter','Which class writes dictionaries as CSV rows?'),('Sniffer','Find the class that guesses a CSV dialect.')],
'contextlib':[('suppress','Ignore specified exceptions inside a with block.'),('closing','Close a resource when leaving a context.'),('redirect_stdout','Send standard output to a different stream.'),('redirect_stderr','Redirect standard error to another stream.')],
'shutil':[('copytree','Copy an entire directory recursively.'),('rmtree','Delete a directory tree recursively.'),('which','Find an executable on the search path.'),('make_archive','How can I create a compressed archive?'),('move','Relocate a file or directory.')]}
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
