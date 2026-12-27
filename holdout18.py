"""Fixed, offline declaration benchmark. Do not train or tune on this set."""
import ast, hashlib, json, os, re, sqlite3, sys, tempfile
from contextlib import closing
from pathlib import Path
os.environ['HF_HUB_OFFLINE']='1'
import live, rag, grounded15
ROOT=Path(__file__).resolve().parent
MODULES=('calendar','statistics','textwrap','shutil','urllib/parse','ipaddress')
def digest(b):
    return hashlib.sha256(b.replace(b'\r\n',b'\n')).hexdigest()

def cases(src):
    selected=[]
    for n in ast.parse(src).body:
        if not isinstance(n,(ast.FunctionDef,ast.ClassDef)) or n.name.startswith('_'):continue
        doc=ast.get_docstring(n)
        if not doc:continue
        desc=re.split(r'\.\s|\n',doc)[0].strip()[:160]
        if len(desc)<20 or re.search(r'\b'+re.escape(n.name)+r'\b',desc,re.I):continue
        selected.append((n.name,n.lineno,desc))
    return selected[:4]

def run():
    if sys.version_info[:2]!=(3,12):raise ValueError('Use CPython 3.12')
    rows=[]
    hashes={}
    for module in MODULES:
        src=(Path(os.__file__).parent/(module+'.py')).read_bytes()
        hashes[module]=digest(src)
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            filename=module.split('/')[-1]+'.py'
            (root/filename).write_bytes(src)
            store=root/'tmp.sqlite'
            with closing(sqlite3.connect(store)) as db:live.record(db,root)
            agent=rag.Assistant(store)
            for name,line,desc in cases(src):
                for kind,q in [('named','Where is '+name+' declared?'),('description','Which declaration fits this description? '+desc)]:
                    item=dict(module=module,name=name,line=line,kind=kind,questionHash=digest(q.encode()))
                    for arm,options in [('default',{}),('neural',dict(mode='minilm',model=grounded15.NAME))]:
                        r=agent.run(dict(scan=1,q=q,**options))
                        if arm=='neural' and r['mode']!='minilm':raise RuntimeError('Embedding fallback')
                        first=r['answer'].splitlines()[0] if r['answer'] else ''
                        pick=next((v for v in r['refs'] if '['+v['ref']+']' in first),None)
                        hit=bool(pick and pick['kind']=='Symbol' and pick['text']=='Declares '+name and pick['line']==line and pick['path']==filename)
                        item[arm]=dict(hit=hit,provider=r['provider'],line=pick['line'] if pick else None,tokens=r['input'],alerts=r['alerts'])
                    rows.append(item)
            print(module,len(rows),flush=True)
    files=['rank17.py','engine.py','rag.py','grounded15.py','holdout18.py']
    return dict(python=sys.version.split()[0],sources=hashes,code={f:digest((ROOT/f).read_bytes()) for f in files},rows=rows)

if __name__=='__main__':
    result=run()
    Path('holdout18.json').write_text(json.dumps(result,indent=2),encoding='utf8')
