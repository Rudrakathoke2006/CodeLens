"""Run python observe.py demo [--watch]. Trusted local Python fixtures only."""
import ast, html, json, sqlite3, sys, time
from pathlib import Path

# Each tuple holds a label, possible benefit, alternative and verification task.
rules = {
 "python": ("Language / Python", "Readable typed handlers", "Go for CPU-heavy services", "Profile CPU before changing languages."),
 "psycopg": ("Database / PostgreSQL driver", "Transactions can group ledger writes", "SQLite for a single local writer", "Check transaction boundaries and lock waits."),
 "jwt": ("Auth / JWT import", "Signed tokens can support local verification", "Server sessions for central revocation", "Inspect verification and revocation. An import proves neither."),
 "get": ("API / HTTP GET decorator", "Resource reads suit HTTP clients", "gRPC for typed internal calls", "Confirm router type and measure payload sizes."),
 "redis": ("Caching candidate / Redis", "Repeated reads may avoid database work", "No cache for freshness-sensitive reads", "Check actual use. Redis could be a queue. Measure stale reads.")
}
def inspect_file(path):
    source = path.read_text(encoding="utf-8-sig")
    tree = ast.parse(source)
    found = {"python":1}
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for name in node.names:
                found.setdefault(name.name.split(".")[0], node.lineno)
        if isinstance(node, ast.ImportFrom) and node.module:
            found.setdefault(node.module.split(".")[0], node.lineno)
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            for d in node.decorator_list:
                if isinstance(d, ast.Call) and isinstance(d.func, ast.Attribute) and d.func.attr == "get":
                    found.setdefault("get", d.lineno)
    return [[k,str(path),found[k]] for k in rules if k in found]

def snapshot(root):
    rows, errors = [], []
    for p in sorted(root.rglob("*.py")):
        if p.is_symlink() or not p.resolve().is_relative_to(root):
            continue
        try:
            rows.extend(inspect_file(p))
        except (OSError, SyntaxError, UnicodeError) as exc:
            errors.append(str(p)+" / "+type(exc).__name__)
    return json.dumps([rows, errors])

def render(db):
    panels = []
    for stamp, data in db.execute("select stamp,data from history order by id"):
        rows, errors = json.loads(data)
        cards = ""
        for k,p,n in rows:
            title,why,alt,test = rules[k]
            cards += f"<details><summary>{title}</summary><code>{html.escape(p)} L{n}</code><p>Possible benefit · {why}</p>Compare · {alt}<p>{test}</p></details>"
        panels.append(f"<section hidden>{stamp} UTC <strong>{html.escape(' '.join(errors))}</strong>{cards or '<p>No signals</p>'}</section>")
    page = """<!doctype html><meta charset=utf-8><title>CodeLens</title>
<style>body{max-width:760px;margin:5vh auto;background:#101928;color:#ecf4ff;font:17px/1.6 system-ui;padding:16px}details{background:#1c3046;margin:12px;padding:16px;border-left:3px solid turquoise}summary,input{cursor:pointer}code,strong{color:#ffcd81}input{width:100%}</style>
<h1>CodeLens / Build a banking API</h1>Replay saved scans · refresh to load new scans
<input aria-label="Replay" type=range min=0><output></output>
<p>All choices inferred · open a branch to inspect evidence</p>"""
    page += "".join(panels)+"""<h3>Scale review / hypotheses</h3>
10× · check database pool waits and p95 latency. 100× · test hot accounts and duplicate retries. No load measured.
<script>let s=document.querySelector('input'),a=document.querySelectorAll('section');
s.value=s.max=a.length-1;s.oninput=()=>{a.forEach((e,i)=>e.hidden=i!=s.value);document.querySelector('output').value=(+s.value+1)+' / '+a.length};s.oninput()</script>"""
    Path("report.html").write_text(page,encoding="utf8")

if __name__ == "__main__":
    root = Path(sys.argv[1]).resolve(strict=True)
    if not root.is_dir():
        raise SystemExit("Choose a directory")
    db = sqlite3.connect("history.sqlite")
    db.execute("create table if not exists history(id integer primary key,stamp text,data text)")
    while True:
        data = snapshot(root)
        if db.execute("select data from history order by id desc limit 1").fetchone() != (data,):
            with db:
                db.execute("insert into history(stamp,data) values(current_timestamp,?)",(data,))
        render(db)
        if "--watch" not in sys.argv:
            break
        time.sleep(2)
