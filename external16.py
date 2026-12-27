"""One-pass external benchmark. Read wheel sources as data only. Never import the projects."""
import ast,hashlib,io,json,os,sqlite3,tempfile,urllib.request,zipfile
from pathlib import Path
from contextlib import closing
os.environ['HF_HUB_OFFLINE']='1'
import rag,grounded15,live
ROOT=Path(__file__).resolve().parent
PROJECTS={
'flask':('3.1.0','d667207822eb83f1c4b50949b1623c8fc8d51f2341d65f72e1a1815397551136',[
 ('app','Flask',None),('helpers','send_file',None),('templating','render_template',None),
 ('helpers','url_for','Where is the helper that builds a URL for an endpoint declared?'),
 ('templating','render_template_string','Which function renders a template from a string?'),
 ('app','test_client','Where does the application define its test client?')]),
'requests':('2.32.3','70761cfe03c773ceb22aa2f671b4757976145175cdfca038c02654d061d6dcc6',[
 ('sessions','Session',None),('adapters','HTTPAdapter',None),('utils','get_environ_proxies',None),
 ('models','PreparedRequest','Which class represents a prepared request?'),
 ('utils','guess_json_utf','Where is the JSON text encoding guessed?'),
 ('sessions','merge_setting','Which helper merges session settings?')]),
'click':('8.1.8','63c132bbbed01578a06712a2d1f497bb62d9c1c0d329b7903a866228027263b2',[
 ('core','Command',None),('testing','CliRunner',None),('utils','open_file',None),
 ('utils','get_app_dir','Where is the application directory helper defined?'),
 ('testing','Result','What class represents the result of a CLI test?'),
 ('core','Option','Which class declares a command line option?')])}

def source(root,project,ver,digest,cases):
    with urllib.request.urlopen(f'https://pypi.org/pypi/{project}/{ver}/json',timeout=30) as res:
        file=next(f for f in json.load(res)['urls'] if f['digests']['sha256']==digest)
    if not file['url'].startswith('https://files.pythonhosted.org/'):raise ValueError('Unexpected source')
    with urllib.request.urlopen(file['url'],timeout=60) as res:raw=res.read(5000000)
    if hashlib.sha256(raw).hexdigest()!=digest:raise ValueError('Unexpected release')
    with zipfile.ZipFile(io.BytesIO(raw)) as bundle:
        for module in sorted(set(x[0] for x in cases)):
            data=bundle.read(project+'/'+module+'.py')
            (root/(module+'.py')).write_bytes(data)
    labels=[]
    for module,name,q in cases:
        path=module+'.py'
        tree=ast.parse((root/path).read_bytes())
        lines=[n.lineno for n in ast.walk(tree) if isinstance(n,(ast.ClassDef,ast.FunctionDef,ast.AsyncFunctionDef)) and n.name==name]
        if not lines:raise ValueError((project,name))
        labels.append(dict(project=project,version=ver,file=path,lines=lines,name=name,group='semantic' if q else 'named',query=q or 'Where is '+name+' declared?'))
    return labels

def matches(ref,c):
    return ref['path']==c['file'] and ref['line'] in c['lines'] and ref['kind']=='Symbol' and ref['text']=='Declares '+c['name']

def run():
    report=[]
    with tempfile.TemporaryDirectory() as tmp:
        for project,(version,digest,cases) in PROJECTS.items():
            root=Path(tmp)/project
            root.mkdir()
            labels=source(root,project,version,digest,cases)
            dbfile=root/'labels.sqlite'
            with closing(sqlite3.connect(dbfile)) as db:live.record(db,root)
            engine=rag.Assistant(dbfile)
            for c in labels:
                query=c['query']
                baseline=engine.run(dict(q=query,mode='local',scan=1))
                result=engine.run(dict(q=query,mode='minilm',model=grounded15.NAME,scan=1))
                if result['mode']!='minilm':raise RuntimeError('MiniLM unavailable')
                refs=result['refs']
                selected=[r for r in refs if r['snippet']==result['answer']]
                c.update(keyword=any(matches(r,c) for r in baseline['refs'][:1]),
                    retrieved=any(matches(r,c) for r in refs[:3]),
                    correct=result['provider']==grounded15.NAME and any(matches(r,c) for r in selected),
                    fallback=result['provider']!=grounded15.NAME,
                    returned=[r['path']+'#'+str(r['line']) for r in selected])
                print(project,c['name'],c['correct'],c['returned'],flush=True)
                report.append(c)
    hashes={f:hashlib.sha256((ROOT/f).read_bytes().replace(b'\r\n',b'\n')).hexdigest() for f in ('rag.py','engine.py','live.py','grounded15.py','external16.py')}
    return dict(rows=report,hashes=hashes)

if __name__=='__main__':
    report=run()
    (ROOT/'external-results.json').write_text(json.dumps(report,indent=2),encoding='utf8')
    print({k:sum(r[k] for r in report['rows']) for k in ('keyword','retrieved','correct','fallback')})
