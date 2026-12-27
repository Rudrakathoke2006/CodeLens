"""Versioned local transfer benchmark. Never execute source files from the test corpus."""
import json,tempfile,sqlite3,ast,sys
from pathlib import Path
from contextlib import closing
import evaluate19 as prior,live,rag,holdout18
TRANSFER={
'glob':[('glob','Which function lists file names matching a wildcard pattern?'),('iglob','Which helper yields matching pathnames one at a time as an iterator?'),('escape','Which function protects wildcard characters so they are treated literally?')],
'tempfile':[('TemporaryDirectory','Which class creates a temporary directory and removes it after use?'),('NamedTemporaryFile','Which function makes a temporary file with a visible name?'),('gettempdir','Where is the default directory for temporary files chosen?')],
'pathlib':[('PureWindowsPath','Which class represents Windows paths independently of the current operating system?'),('PosixPath','Which class represents concrete filesystem paths on Unix?'),('Path','Which class chooses a filesystem path implementation according to the current platform?')],
'zipfile/__init__':[('is_zipfile','Which function checks whether a file is a valid ZIP archive?'),('ZipInfo','Which class holds metadata about one entry inside a ZIP file?'),('ZipFile','Which class opens a ZIP archive for writing and reading?')],
'configparser':[('DuplicateSectionError','Which exception indicates that a configuration section was specified twice?'),('MissingSectionHeaderError','Which exception reports a missing configuration section header?'),('ConfigParser','Which class parses configuration files with interpolated option values?')],
'queue':[('PriorityQueue','Which class retrieves items in order of priority?'),('LifoQueue','Which queue class retrieves the most recently added entry first?'),('Queue','Which class implements a first in first out queue?')]}
def run(mode):
    rows=[]
    hashes={}
    with tempfile.TemporaryDirectory() as tmp:
        root=Path(tmp)
        for mod,cases in TRANSFER.items():
            src=prior.source(mod)
            hashes[mod]=holdout18.digest(src)
            filename=mod+'.py'
            (root/filename).parent.mkdir(exist_ok=True)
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
    mode=sys.argv[1]
    if mode not in ('baseline','local','minilm'):raise SystemExit('Choose baseline, local or minilm')
    result=run('local' if mode=='baseline' else mode)
    path=Path(mode+'20.json')
    if path.exists():raise SystemExit('Preserve recorded results. Run in a fresh directory.')
    path.write_text(json.dumps(result,indent=2),encoding='utf8')
    print(mode,sum(r['hit'] for r in result['rows']))
