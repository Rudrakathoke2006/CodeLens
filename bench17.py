"""Run from the release folder. Parse source only."""
import external16 as ex, tempfile,time,tarfile,json,hashlib,sqlite3
from pathlib import Path
import rag,live
from contextlib import closing
sources={
'django':('5.2.1','57fe1f1b59462caed092c80b3dd324fd92161b620d59a9ba9181c34746c97284',[
('shortcuts','get_object_or_404'),('http/response','JsonResponse'),('core/paginator','Paginator'),('utils/text','slugify'),('urls/base','reverse'),('forms/models','model_to_dict')]),
'sympy':('1.14.0','d3d3fe8df1e5a0b42f0e7bdf50541697dbe7d23746e894990c030e2b05e72517',[
('core/symbol','Symbol'),('core/numbers','Rational'),('solvers/solvers','solve'),('integrals/integrals','integrate'),('simplify/simplify','simplify'),('matrices/dense','eye')])}

def large(root,name):
    version,digest,cases=sources[name]
    path=Path('../'+name+'.tgz')
    assert hashlib.sha256(path.read_bytes()).hexdigest()==digest
    prefix=f'{name}-{version}/{name}/'
    with tarfile.open(path) as archive:
        for m in archive:
            if m.isfile() and m.name.startswith(prefix) and m.name.endswith('.py'):
                p=(root/m.name[len(prefix):]).resolve()
                if not p.is_relative_to(root.resolve()):raise ValueError(m.name)
                p.parent.mkdir(exist_ok=True,parents=True)
                p.write_bytes(archive.extractfile(m).read())
    labels=[]
    for module,symbol in cases:
        path=module+'.py'
        lines=[n.lineno for n in ex.ast.parse((root/path).read_bytes()).body if getattr(n,'name','')==symbol]
        assert lines,(name,symbol)
        labels.append(dict(name=symbol,file=path,lines=lines,query='Where is '+symbol+' declared?'))
    return labels

def run(small=False):
    report=json.loads(Path('results17.json').read_text()) if small else {}
    for name in (list(ex.PROJECTS) if small else [*sources,*ex.PROJECTS]):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            labels=large(root,name) if name in sources else ex.source(root,name,*ex.PROJECTS[name])
            files=len(list(root.rglob('*.py')))
            t=time.perf_counter()
            live.signature(root)
            idle=round(1000*(time.perf_counter()-t),1)
            dbfile=root/'bench.sqlite'
            start=time.perf_counter()
            with closing(sqlite3.connect(dbfile)) as db:
                live.record(db,root)
                elapsed=round(time.perf_counter()-start,2)
                scan=json.loads(db.execute('select data from scans where id=1').fetchone()[0])
            a=rag.Assistant(dbfile)
            for c in labels:
                result=a.run(dict(q=c['query'],scan=1))
                refs=result['refs']
                c.update(hit=any(ex.matches(r,c) for r in refs[:1]),ms=result['ms'],top=[r['snippet'] for r in refs[:1]])
            summary=dict(idle_ms=idle,files=files,scanned=len(scan['files']),errors=len(scan['errors']),seconds=elapsed,facts=len(rag.facts(scan)),hits=sum(c['hit'] for c in labels))
            print(name,summary,flush=True)
            report[name]=dict(**summary,rows=labels)
    Path('results17.json').write_text(json.dumps(report,indent=2),encoding='utf8')
if __name__=='__main__':run()
