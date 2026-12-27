from contextlib import closing
"""Local CodeLens dashboard. Run python live.py demo."""
import ast
from architecture import python_detail,schema,cycles,gitlog
from engine import inventory,link,LANG
import hashlib
import json
import sqlite3
import sys
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from observe import rules
from presentation import dashboard
from rag import Assistant

HERE = Path(__file__).parent
SKIP = {".venv", "venv", "node_modules", "__pycache__", "build", "dist","vendor","target","out"}


def analyze(source,symbols=None):
    tree = ast.parse(source)
    if symbols is not None:
        import describe19
        describe19.index(tree,symbols)
    imports, routers = {}, set()
    facts = {"python": 1}
    for node in tree.body:
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            if getattr(node, "level", 0):
                continue
            for item in node.names:
                if isinstance(node, ast.ImportFrom):
                    name = f"{node.module}.{item.name}"
                    local = item.asname or item.name
                else:
                    name = item.name
                    local = item.asname or name.split(".")[0]
                imports[local] = name
                package = name.split(".")[0]
                if package in ("jwt", "redis", "psycopg"):
                    facts.setdefault(package, node.lineno)
        if isinstance(node, ast.Assign) and isinstance(node.value, ast.Call):
            func = ast.unparse(node.value.func)
            base, _, suffix = func.partition(".")
            target = imports.get(base, "") + ("." + suffix if suffix else "")
            for var in node.targets:
                if isinstance(var, ast.Name):
                    routers.discard(var.id)
                    if target in ("fastapi.FastAPI", "fastapi.APIRouter"):
                        routers.add(var.id)
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            for d in node.decorator_list:
                if (isinstance(d, ast.Call) and isinstance(d.func, ast.Attribute)
                        and d.func.attr == "get" and isinstance(d.func.value, ast.Name)
                        and d.func.value.id in routers):
                    facts.setdefault("get", d.lineno)
    return facts


from collections import OrderedDict
from copy import deepcopy
_parsed=OrderedDict()

def scan(root):
    root = root.resolve()
    files, errors = [], []
    for directory, dirs, names in root.walk():
        dirs[:] = sorted(d for d in dirs if d not in SKIP and not d.startswith(".")
                         and not (directory/d).is_junction())
        for name in sorted(names):
            p = directory/name
            if p.suffix not in LANG and p.suffix!=".sql" or p.is_symlink():
                continue
            path = p.relative_to(root).as_posix()
            try:
                if not p.resolve().is_relative_to(root) or p.stat().st_size > 500000:
                    errors.append(path + " skipped")
                    continue
                source = p.read_text(encoding="utf-8-sig")
                revision=hashlib.sha256(source.encode()).hexdigest()
                cache_key=(path,revision)
                if cache_key in _parsed:
                    _parsed.move_to_end(cache_key)
                    files.append(deepcopy(_parsed[cache_key]))
                    continue
                before=len(errors)
                if p.suffix==".sql":
                    info=dict(language="SQL",imports=[],routes=[],symbols=[],package="",tables=schema(source))
                    if not info['tables'] and 'create table' in source.lower():
                        errors.append(path+" / unsupported DDL")
                else:
                    info=inventory(path,source)
                if p.suffix==".py":
                    info.update(python_detail(source,info['routes']))
                files.append(dict(path=path,revision=revision,
                                  facts=analyze(source,info['symbols']) if p.suffix==".py" else {}, **info))
                if len(errors)==before and len(source)<20000:
                    _parsed[cache_key]=deepcopy(files[-1])
                    if len(_parsed)>2000:_parsed.popitem(last=False)
            except (OSError, ValueError, SyntaxError, RecursionError) as exc:
                errors.append(path + " / " + type(exc).__name__)
    link(files)
    return json.dumps(dict(files=files, errors=errors,cycles=cycles(files),commits=gitlog(root)))


def signature(root):
    """Fast idle check. A periodic content scan covers preserved metadata."""
    state=[]
    for base, dirs, names in root.walk():
        dirs[:]=sorted(d for d in dirs if d not in SKIP and not d.startswith('.') and not (base/d).is_junction())
        for name in sorted(names):
            p=base/name
            if p.suffix not in LANG and p.suffix!='.sql':continue
            try:
                st=p.lstat()
                state.append((p,st.st_mtime_ns,st.st_size,st.st_mode))
            except OSError:state.append((p,None))
    return state

def record(db, root):
    data = scan(root)
    with db:
        db.execute("CREATE TABLE IF NOT EXISTS scans(id INTEGER PRIMARY KEY, stamp DEFAULT CURRENT_TIMESTAMP, data TEXT)")
        if db.execute("SELECT data FROM scans ORDER BY id DESC LIMIT 1").fetchone() != (data,):
            db.execute("INSERT INTO scans(data) VALUES (?)", (data,))


from activity import capture, database, initialize, paused, pulse
from http.server import ThreadingHTTPServer
from threading import Thread
import argparse
import time


def history(filename, root):
    with closing(sqlite3.connect(filename)) as db:
        rows = [dict(id=i,stamp=t,**json.loads(data))
                for i,t,data in db.execute("SELECT * FROM scans ORDER BY id DESC LIMIT 100")]
        muted=paused(db)
        db.row_factory = sqlite3.Row
        events = [dict(r) for r in db.execute(
            "SELECT id,stamp,origin,stage,tool,path,session,turn,choice,reason,model,inp,out,simulation,EXISTS(SELECT 1 FROM native_receipts n WHERE n.ident=activity.id) AS native FROM activity LEFT JOIN telemetry ON activity.id=telemetry.ident ORDER BY id DESC LIMIT 100")]
        usage=pulse(db)
    return dict(usage=usage,paused=muted,project=root.name,rules=rules,rows=rows[::-1],events=events)


def recent_agents(db):
    events=[]
    for origin in ('Claude','Cursor'):
        row=db.execute("""SELECT a.id,a.stamp,a.stage,a.tool,
            CASE WHEN h.ident IS NOT NULL THEN 'Hook' ELSE 'Stream' END
            FROM activity a LEFT JOIN hook_receipts h ON h.ident=a.id
            LEFT JOIN native_receipts n ON n.ident=a.id
            WHERE a.origin=? AND (h.ident IS NOT NULL OR n.ident IS NOT NULL)
            ORDER BY a.id DESC LIMIT 1""",(origin,)).fetchone()
        if row:
            events.append(dict(host=origin,id=row[0],stamp=row[1],stage=row[2],tool=row[3],channel=row[4]))
    return events

class Dashboard(BaseHTTPRequestHandler):
    def do_POST(self):
        port=self.server.server_port
        host=self.headers.get('Host','')
        if (host not in (f'127.0.0.1:{port}',f'localhost:{port}') or
                self.headers.get('Origin')!='http://'+host or
                self.headers.get('Content-Type')!='application/json' or self.path not in ('/ask','/benchmark','/coach','/pulse-summary')):
            # Closing with unread bytes can reset the connection on Windows.
            # Discard a bounded body without parsing or dispatching it.
            try:
                length=int(self.headers.get('Content-Length',0))
                if 0<length<=8192 and 'Transfer-Encoding' not in self.headers:
                    self.connection.settimeout(1)
                    self.rfile.read(length)
            except (ValueError,OSError):
                pass
            return self.send_error(403)
        try:
            length=int(self.headers.get('Content-Length',0))
            if not 0<length<=8192: raise ValueError()
            opts=json.loads(self.rfile.read(length))
            if self.path=='/pulse-summary':
                import rag
                brief=opts.get('brief')
                if not isinstance(brief,str) or not 1<=len(brief)<=1600: raise ValueError()
                model=rag.choose(rag.models(),rag.memory())
                summary=None
                if model not in ('extract','cloud'):
                    refs=[dict(snippet=f'[E{i}] {line}') for i,line in enumerate(brief.splitlines(),1)]
                    summary=rag.generate(model,'Summarize recorded activity. Label demo events and keep uncertainty.',refs)[0]
                body=json.dumps(dict(summary=summary)).encode()
            elif self.path=='/coach':
                from coach import coach
                body=json.dumps(coach(opts)).encode()
            elif self.path=='/benchmark':
                from performance import benchmark
                body=json.dumps(benchmark(port,opts['count'])).encode()
            else:
                body=json.dumps(self.server.assistant.run(opts)).encode()
        except Exception:
            return self.send_error(400,'Check question, scan and provider settings')
        self.send_response(200)
        self.send_header('Content-Type','application/json')
        self.send_header('Cache-Control','no-store')
        self.send_header('Content-Length',str(len(body)))
        self.end_headers()
        try:
            self.wfile.write(body)
        except (ConnectionAbortedError,ConnectionResetError,BrokenPipeError):
            return  # Browser navigated away before the response finished.

    def do_GET(self):
        port = self.server.server_port
        if self.headers.get("Host") not in (f"127.0.0.1:{port}",f"localhost:{port}"):
            return self.send_error(403)
        if self.path == "/":
            body = self.server.page
            mime = "text/html"
        elif self.path == "/readiness":
            import os
            from activity import HOSTS
            with closing(sqlite3.connect(self.server.filename)) as db:
                counts=dict(db.execute('SELECT origin,count(*) FROM activity JOIN hook_receipts ON id=ident GROUP BY origin'))
                body=json.dumps(dict(schema=db.execute('PRAGMA user_version').fetchone()[0],paused=paused(db),
                    hidden=os.getenv('CODELENS_HIDE_PATHS')=='1',hooks={h:counts.get(h,0) for h in HOSTS.values()})).encode()
            mime='application/json'
        elif self.path == "/metrics":
            from performance import metrics
            body=metrics().encode()
            mime='text/plain; version=0.0.4'
        elif self.path == "/summary":
            with closing(sqlite3.connect(self.server.filename)) as db:
                scan_id=db.execute('SELECT max(id) FROM scans').fetchone()[0]
                stats=getattr(self.server,'last_summary',None)
                if not stats or stats['id']!=scan_id:
                    payload=db.execute('SELECT data FROM scans WHERE id=?',(scan_id,)).fetchone()[0]
                    snapshot=json.loads(payload)
                    items=snapshot['files']
                    stats=dict(id=scan_id,files=len(items),routes=sum(len(f['routes']) for f in items),
                        tables=sum(len(f.get('tables',[])) for f in items),warnings=len(snapshot['errors']))
                    self.server.last_summary=stats
                import verify21
                states={host.title():verify21.setup(self.server.root,host) for host in ('claude','cursor')}
                body=json.dumps(dict(stats,agents=recent_agents(db),paused=paused(db),hookState=states)).encode()
            mime='application/json'
        elif self.path == "/history":
            body = json.dumps(history(self.server.filename,self.server.root)).encode()
            mime = "application/json"
        else:
            return self.send_error(404)
        self.send_response(200)
        self.send_header("Content-Type", mime+"; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Frame-Options", "DENY")
        self.send_header("Content-Security-Policy", "default-src 'self'; script-src 'unsafe-inline'; style-src 'unsafe-inline'")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        try:
            self.wfile.write(body)
        except (ConnectionAbortedError,ConnectionResetError,BrokenPipeError):
            return  # Browser navigated away before the response finished.

    def log_message(self,*args):
        pass


def launch(root,port):
    page=dashboard().encode()
    filename = database(root)
    writer = sqlite3.connect(filename)
    initialize(writer)
    writer.execute('CREATE INDEX IF NOT EXISTS activity_recent ON activity(origin,id)')
    record(writer,root)
    try:
        server = ThreadingHTTPServer(("127.0.0.1",port),Dashboard)
    except OSError:
        server = ThreadingHTTPServer(("127.0.0.1",0),Dashboard)
    server.page=page
    server.root,server.filename = root,filename
    server.assistant=Assistant(filename)
    Thread(target=server.serve_forever,daemon=True).start()
    # Probe both routes before announcing readiness. Bypass proxy settings.
    import http.client
    try:
        for path in ("/","/history"):
            with closing(http.client.HTTPConnection("127.0.0.1",server.server_port,timeout=30)) as client:
                client.request("GET",path)
                res = client.getresponse()
                if res.status!=200 or not res.read():
                    raise RuntimeError("Dashboard failed readiness check")
    except Exception:
        server.shutdown()
        server.server_close()
        writer.close()
        raise
    return server,writer


def saves(root):
    for line in sys.stdin.buffer:
        try:
            capture(root,"VS Code",dict(hook_event_name="Save",tool_name="Save",
                                        tool_input=dict(file_path=json.loads(line)["path"])))
        except Exception as error:
            print(type(error).__name__,file=sys.stderr)
    # The extension host closed its pipe.
    import _thread
    _thread.interrupt_main()


if __name__=="__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("root",type=Path,nargs="?",default=HERE/"demo")
    parser.add_argument("--port",type=int,default=0)
    parser.add_argument("--open",action="store_true")
    parser.add_argument("--extension",action="store_true")
    args = parser.parse_args()
    root = args.root.resolve(strict=True)
    if not root.is_dir():
        parser.error("Select a directory")
    last=signature(root)
    server,writer = launch(root,args.port)
    refreshed=time.monotonic()
    url = f"http://127.0.0.1:{server.server_port}/"
    print(url,flush=True)
    if args.open:
        import webbrowser
        webbrowser.open(url)
    if args.extension:
        Thread(target=saves,args=(root,),daemon=True).start()
    try:
        while True:
            time.sleep(1)
            current=signature(root)
            if current!=last or time.monotonic()-refreshed>=60:
                record(writer,root)
                last=current
                refreshed=time.monotonic()
    except KeyboardInterrupt:
        pass
    finally:
        server.shutdown()
        server.server_close()
        writer.close()








