"""Static inventory. Store declarations, never execute project code."""
import ast
import importlib
import posixpath
import re
import sys
from pathlib import Path
from functools import lru_cache
if sys.platform=='win32' and sys.version_info[:2]==(3,12):
    sys.path.insert(0,str(Path(__file__).parent/'vendor'))
from tree_sitter import Language, Parser

LANG = {'.py':'Python','.js':'JavaScript','.jsx':'JavaScript','.ts':'TypeScript',
        '.tsx':'TSX','.java':'Java','.kt':'Kotlin'}

@lru_cache(None)
def parser(lang):
    module = 'typescript' if lang=='TSX' else lang.lower()
    grammar = importlib.import_module('tree_sitter_'+module)
    entry = 'language_'+lang.lower() if module=='typescript' else 'language'
    return Parser(Language(getattr(grammar,entry)()))

def walk(root):
    stack=[root]
    while stack:
        node=stack.pop()
        yield node
        stack.extend(reversed(node.named_children))

def text(n):
    return n.text.decode() if n else ''

def inventory(path,source):
    lang=LANG[Path(path).suffix]
    root=parser(lang).parse(source.encode()).root_node
    if root.has_error:
        raise SyntaxError('Incomplete parse')
    imports, symbols, routes = [],[],[]
    def dep(name,line):
        imports.append(dict(name=name,line=line))
    def route(method,url,line,framework):
        if url.startswith('/') and '$' not in url:
            routes.append(dict(method=method.upper(),url=url,line=line,framework=framework))
    web=lang in ('JavaScript','TypeScript','TSX')
    package=''
    express=set()
    apps=set()
    spring=False
    for n in walk(root):
        kind=n.type
        line=n.start_point[0]+1
        if kind in ('function_definition','function_declaration','class_definition','class_declaration','method_declaration','method_definition','interface_declaration'):
            name=n.child_by_field_name('name')
            if name:
                symbols.append(dict(name=text(name),line=line,**({'nested':True} if lang=='Python' and n.start_point[1]>0 else {})))
        if web:
            if kind=='import_statement':
                name=text(n.child_by_field_name('source'))[1:-1]
                if name:
                    dep(name,line)
                if name=='express':
                    m=re.match(r'import\s+(\w+)',text(n))
                    if m: express.add(m[1])
            if kind=='variable_declarator':
                var=text(n.child_by_field_name('name'))
                v=text(n.child_by_field_name('value'))
                if re.fullmatch(r"""require\(['"]express['"]\)""",v): express.add(var)
                if any(v in (e+'()',e+'.Router()') for e in express): apps.add(var)
            if kind=='call_expression':
                fn=text(n.child_by_field_name('function'))
                args=n.child_by_field_name('arguments')
                if args and args.named_children and args.named_children[0].type=='string':
                    literal=text(args.named_children[0])[1:-1]
                    if fn=='require': dep(literal,line)
                    obj,_,verb=fn.partition('.')
                    if obj in apps and verb in ('get','post','patch','put','delete') and len(args.named_children)>1:
                        route(verb,literal,line,'Express')
        if kind in ('package_declaration','package_header'):
            package=text(n).split()[1].rstrip(';')
        if kind in ('import_declaration','import') and lang in ('Java','Kotlin'):
            name=text(n).replace('import static ','import ').split()[1].rstrip(';')
            dep(name,line)
            spring |= name.startswith('org.springframework.web.bind.annotation.')
        if spring and kind in ('annotation','marker_annotation'):
            m=re.fullmatch(r'@(Get|Post|Put|Delete|Patch)Mapping\s*\(\s*(?:(?:path|value)\s*=\s*)?"([^"]+)"\s*\)',text(n))
            if m: route(*m.groups(),line,'Spring')
    if lang=='Python':
        tree=ast.parse(source)
        aliases,routers={},set()
        for n in tree.body:
            if isinstance(n,ast.Import):
                for a in n.names:
                    dep(a.name,n.lineno)
                    aliases[a.asname or a.name]=a.name
            if isinstance(n,ast.ImportFrom):
                if n.module: dep('.'*n.level+n.module,n.lineno)
                for a in n.names:
                    if not n.module: dep('.'*n.level+a.name,n.lineno)
                    if not n.level: aliases[a.asname or a.name]=n.module+'.'+a.name
            if isinstance(n,ast.Assign):
                func=ast.unparse(n.value.func) if isinstance(n.value,ast.Call) else ''
                head,dot,tail=func.partition('.')
                for target in n.targets:
                    name=ast.unparse(target)
                    routers.discard(name)
                    if aliases.get(head,'')+dot+tail in ('fastapi.FastAPI','fastapi.APIRouter'):
                        routers.add(name)
            if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)):
                for d in n.decorator_list:
                    if isinstance(d,ast.Call) and d.args and isinstance(d.args[0],ast.Constant):
                        obj,_,verb=ast.unparse(d.func).partition('.')
                        url=d.args[0].value
                        if obj in routers and verb in ('get','post','put','delete','patch') and isinstance(url,str):
                            route(verb,url,d.lineno,'FastAPI')
    return dict(language=lang,imports=imports,symbols=symbols,routes=routes,package=package)

def link(files):
    paths={f['path'] for f in files}
    classes={}
    for f in files:
        for sym in f['symbols']:
            key=(f['package']+'.'+sym['name']).strip('.')
            classes.setdefault(key,set()).add(f['path'])
    for f in files:
        directory=posixpath.dirname(f['path'])
        for imp in f['imports']:
            name=imp['name']
            matches=set()
            if f['language']=='Python':
                level=len(name)-len(name.lstrip('.'))
                base=posixpath.normpath(posixpath.join(directory if level else '', '../'*max(0,level-1)+name[level:].replace('.','/')))
                matches=paths & {base+'.py',base+'/__init__.py'}
            elif f['language'] in ('Java','Kotlin'):
                matches=classes.get(name,set())
            elif name.startswith('.'):
                base=posixpath.normpath(posixpath.join(directory,name))
                matches=paths & ({base}|{base+mid+ext for mid in ('','/index') for ext in ('.js','.ts','.tsx','.jsx')})
            imp['target']=next(iter(matches)) if len(matches)==1 else None

