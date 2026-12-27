"""One fixed multi-module transfer set plus separate Phase 18 replay."""
import ast,hashlib,json,os,sqlite3,tempfile
from pathlib import Path
from contextlib import closing
import live,rag,holdout18
FRESH={
'base64':[
 ('b64encode','Which function turns bytes into Base64 encoded bytes?'),
 ('urlsafe_b64decode','Which function decodes Base64 data using a URL safe alphabet?'),
 ('b32decode','Which function decodes a Base32 encoded string?')],
'heapq':[
 ('nlargest','Which function finds the biggest n elements in a collection?'),
 ('nsmallest','Which function gives the n smallest values from an iterable?'),
 ('merge','Which helper combines multiple sorted inputs in order?')],
'fnmatch':[
 ('filter','Which helper keeps only names matching a pattern?'),
 ('translate','Which function converts a shell pattern into a regular expression?'),
 ('fnmatchcase','Which function compares a filename to a pattern while respecting case?')],
'bisect':[
 ('bisect_left','Which function finds the insertion point before existing equal entries?'),
 ('insort_right','Which function inserts a new item after other equal values in a sorted list?'),
 ('bisect_right','Which function returns the insertion index to the right of identical items?')],
'difflib':[
 ('unified_diff','Which function produces unified diff output from two sequences?'),
 ('get_close_matches','Which helper finds good enough word matches from candidate possibilities?'),
 ('restore','Which function reconstructs one of the original sequences from a delta?')],
'csv':[
 ('DictReader','Which class reads CSV records as dictionaries?'),
 ('DictWriter','Which class writes dictionaries as CSV rows?'),
 ('Sniffer','Which class can infer the dialect of sample CSV data?')]}
def source(mod):
    return (Path(os.__file__).parent/(mod+'.py')).read_bytes()

def evaluate(modules,replay=False):
    rows=[]
    with tempfile.TemporaryDirectory() as tmp:
        root=Path(tmp)
        for mod in modules:
            src=source(mod)
            filename=mod.split('/')[-1]+'.py'
            (root/filename).write_bytes(src)
            if replay:
                cases=[(name,line,'Which declaration fits this description? '+desc) for name,line,desc in holdout18.cases(src)]
            else:
                lines={n.name:n.lineno for n in ast.parse(src).body if hasattr(n,'name')}
                cases=[(name,lines[name],q) for name,q in FRESH[mod]]
            for name,line,q in cases:
                rows.append(dict(path=filename,name=name,line=line,q=q))
        db=root/'data.sqlite'
        with closing(sqlite3.connect(db)) as c:live.record(c,root)
        a=rag.Assistant(db)
        for item in rows:
            result=a.run(dict(q=item['q'],scan=1))
            first=result['answer'].splitlines()[0]
            ref=next((r for r in result['refs'] if '['+r['ref']+']' in first),None)
            item.update(hit=bool(ref and ref['text']=='Declares '+item['name'] and ref['line']==item['line'] and ref['path']==item['path']),provider=result['provider'],returned=ref and [ref['path'],ref['line']])
            if replay:item.pop('q')
    return rows

def run():
    return dict(fresh=evaluate(FRESH),replay=sum([evaluate([mod],True) for mod in holdout18.MODULES],[]),
        sources={m:holdout18.digest(source(m)) for m in list(FRESH)+list(holdout18.MODULES)})
if __name__=='__main__':
    data=run()
    Path('results19.json').write_text(json.dumps(data,indent=2),encoding='utf8')
    print({k:sum(i['hit'] for i in data[k]) for k in ('fresh','replay')})
