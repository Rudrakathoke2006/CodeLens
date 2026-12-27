"""Phase 3. Collect static evidence without running the scanned application."""
import ast
import re
import subprocess
import shutil
import os
import time
from pathlib import Path
from functools import lru_cache

def schema(source):
    """Conservative SQL subset. Split only at commas outside parentheses."""
    source=re.sub(r"--[^\n]*|/\*.*?\*/|'(?:''|[^'])*'",
                  lambda m:' '+ '\n'*m[0].count('\n'),source,flags=re.S)
    tables=[]
    for m in re.finditer(r'\bcreate\s+table\s+(?:if\s+not\s+exists\s+)?(\w+)\s*\(([^;]*)\)\s*(?:;|$)',source,re.I):
        fields,refs,keys=[],[],[]
        depth=start=0
        body=m[2]+','
        for i,c in enumerate(body):
            depth+=(c=='(')-(c==')')
            if depth or c!=',': continue
            part=body[start:i].strip()
            start=i+1
            part=re.sub(r'^constraint\s+\w+\s+','',part,flags=re.I)
            pk=re.match(r'primary\s+key\s*\(([^)]+)',part,re.I)
            if pk:
                keys.extend(x.strip() for x in pk[1].split(','))
                continue
            fk=re.match(r'foreign\s+key\s*\(\s*(\w+)\s*\)',part,re.I)
            if fk: name=fk[1]
            else:
                field=re.match(r'(\w+)\s+(\w+(?:\([\d ,]+\))?)',part)
                if not field or field[1].lower() in ('unique','check','foreign'): continue
                name=field[1]
                fields.append(dict(name=name,type=field[2]))
                if re.search(r'primary\s+key',part,re.I): keys.append(name)
            target=re.search(r'\breferences\s+(\w+)\s*\(\s*(\w+)\s*\)',part,re.I)
            if target: refs.append(dict(column=name,table=target[1],key=target[2]))
        tables.append(dict(name=m[1],line=source.count('\n',0,m.start())+1,fields=fields,refs=refs,keys=keys))
    return tables

def label(n):
    if isinstance(n,ast.Name): return n.id
    if isinstance(n,ast.Attribute): return label(n.value)+'.'+n.attr
    if isinstance(n,ast.Subscript): return label(n.value)+'['+label(n.slice)+']'
    if isinstance(n,ast.Call): return label(n.func)
    if isinstance(n,ast.Tuple): return ', '.join(map(label,n.elts))
    return '?'

def python_detail(source,routes):
    tree=ast.parse(source)
    used={n.id for n in ast.walk(tree) if isinstance(n,ast.Name) and isinstance(n.ctx,ast.Load)}
    result={k:[] for k in ('calls','classes','unused','middleware','functions','reads')}
    functions=(ast.FunctionDef,ast.AsyncFunctionDef)
    def function(n,prefix=''):
        owner=prefix+n.name
        result['functions'].append(dict(name=owner,line=n.lineno))
        args=n.args.posonlyargs+n.args.args+n.args.kwonlyargs
        defaults=[None]*(len(n.args.posonlyargs+n.args.args)-len(n.args.defaults))+n.args.defaults+n.args.kw_defaults
        guards=[]
        request=[]
        for a,d in zip(args,defaults):
            if isinstance(d,ast.Call) and label(d).split('.')[-1] in ('Depends','Security'):
                guards.append(label(d.args[0]) if d.args else 'dependency')
            else: request.append(a.arg+' · '+label(a.annotation))
        for dec in n.decorator_list:
            if label(dec).endswith('.middleware'):
                result['middleware'].append(dict(name=owner,line=dec.lineno))
            for route in routes:
                if route['line']!=dec.lineno: continue
                response=label(n.returns)
                for kw in dec.keywords:
                    if kw.arg=='response_model': response=label(kw.value)
                for child in ast.walk(dec):
                    if isinstance(child,ast.Call) and label(child).split('.')[-1] in ('Depends','Security') and child.args:
                        guards.append(label(child.args[0]))
                route.update(handler=owner,request=request,response=response,guards=guards)
        stack=list(n.body)
        while stack:
            item=stack.pop()
            if isinstance(item,functions+(ast.ClassDef,ast.Lambda)): continue
            stack.extend(ast.iter_child_nodes(item))
            if not isinstance(item,ast.Call): continue
            target=label(item.func)
            result['calls'].append(dict(owner=owner,target=target,line=item.lineno))
            if target.endswith(('.execute','.executemany')) and item.args and isinstance(item.args[0],ast.Constant):
                sql=item.args[0].value
                if isinstance(sql,str):
                    for match in re.finditer(r'\b(?:FROM|JOIN|UPDATE|INTO)\s+(\w+)',sql,re.I):
                        result['reads'].append(dict(owner=owner,target=match[1],line=item.lineno))
    for n in tree.body:
        if isinstance(n,(ast.Import,ast.ImportFrom)) and getattr(n,'module','')!='__future__':
            for alias in n.names:
                local=alias.asname or alias.name.split('.')[0]
                if local!='*' and local not in used:
                    result['unused'].append(dict(name=local,line=n.lineno))
        if isinstance(n,functions): function(n)
        if isinstance(n,ast.ClassDef):
            methods=[m for m in n.body if isinstance(m,functions)]
            result['classes'].append(dict(name=n.name,bases=list(map(label,n.bases)),line=n.lineno,
                fields=[label(x.target)+' · '+label(x.annotation) for x in n.body if isinstance(x,ast.AnnAssign)],
                methods=[m.name for m in methods]))
            for m in methods: function(m,n.name+'.')
        if isinstance(n,ast.Expr) and isinstance(n.value,ast.Call) and label(n.value).endswith('.add_middleware') and n.value.args:
            result['middleware'].append(dict(name=label(n.value.args[0]),line=n.lineno))
    return result

def cycles(files):
    """Two iterative DFS passes find strongly connected components."""
    graph={f['path']:[i['target'] for i in f['imports'] if i['target']] for f in files}
    reverse={k:[] for k in graph}
    for a,edges in graph.items():
        for b in edges: reverse[b].append(a)
    seen=set()
    order=[]
    for start in graph:
        stack=[(start,False)]
        while stack:
            v,done=stack.pop()
            if done: order.append(v)
            elif v not in seen:
                seen.add(v)
                stack.append((v,True))
                stack.extend((w,False) for w in graph[v])
    groups=[]
    while order:
        stack=[order.pop()]
        group=[]
        while stack:
            v=stack.pop()
            if v in seen:
                group.append(v)
                seen.remove(v)
                stack.extend(reverse[v])
        if len(group)>1 or group and group[0] in graph[group[0]]: groups.append(sorted(group))
    return groups

_git={}
def gitlog(root):
    if not (root/'.git').exists(): return []
    stamp=time.monotonic()
    if root in _git and stamp-_git[root][0]<12: return _git[root][1]
    try:
        exe=shutil.which('git')
        if not exe: return []
        env=os.environ.copy()
        for key in ('GIT_DIR','GIT_WORK_TREE','GIT_INDEX_FILE','GIT_COMMON_DIR','GIT_OBJECT_DIRECTORY','GIT_ALTERNATE_OBJECT_DIRECTORIES','GIT_PREFIX'):
            env.pop(key,None)
        raw=subprocess.run([exe,'--no-pager','-C',str(root),'-c','core.fsmonitor=false','log','-10',
             '--no-ext-diff','--no-textconv','--no-renames','--format=@@%h %cs','--numstat','--','.'],
             env=env,capture_output=True,encoding='utf8',errors='replace',timeout=8,check=True).stdout
        rows=[]
        for line in raw.splitlines():
            if line.startswith('@@'): rows.append(dict(commit=line[2:],changes=[]))
            elif rows and line.count('\t')>=2 and len(rows[-1]['changes'])<30:
                plus,minus,path=line.split('\t',2)
                rows[-1]['changes'].append(dict(path=path,plus=plus,minus=minus))
    except (OSError,subprocess.SubprocessError): rows=[]
    _git[root]=(stamp,rows)
    return rows
