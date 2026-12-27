"""Export a blind worksheet or score an anonymized completed copy."""
import csv,json,sys
from pathlib import Path
from holdout18 import digest,cases
import os
def worksheet(data):
    result=[]
    for module,expected in data['sources'].items():
        src=(Path(os.__file__).parent/(module+'.py')).read_bytes()
        if digest(src)!=expected:raise ValueError('Use the recorded CPython version')
        for name,line,desc in cases(src):
            q='Which declaration fits this description? '+desc
            result.append([digest(q.encode()),module,q,'',''])
    return result

def score(data,rows):
    expected={r['questionHash']:r for r in data['rows'] if r['kind']=='description'}
    seen=set()
    hits=0
    for key,module,q,name,line in rows:
        if key in seen or key not in expected or digest(q.encode())!=key or module!=expected[key]['module']:
            raise ValueError('Altered or duplicate question')
        seen.add(key)
        if not name.strip() or not line.isdecimal():raise ValueError('Complete every row')
        hits+=int(name.strip()==expected[key]['name'] and int(line)==expected[key]['line'])
    if seen!=set(expected):raise ValueError('Missing rows')
    return hits,len(seen)

if __name__=='__main__':
    data=json.loads(Path('holdout18.json').read_text())
    if len(sys.argv)==1:
        with open('review.csv','x',newline='',encoding='utf8') as f:
            w=csv.writer(f)
            w.writerow(['id','module','question','symbol','line'])
            w.writerows(worksheet(data))
    else:
        with open(sys.argv[1],newline='',encoding='utf-8-sig') as f:
            rows=csv.reader(f)
            next(rows)
            print('Exact matches',score(data,rows))
