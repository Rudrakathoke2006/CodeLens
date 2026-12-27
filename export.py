"""Generate a portable HTML copy without a running server."""
from presentation import dashboard
from live import HERE, database, history, initialize, record, sqlite3, json, Path, sys
root = Path(sys.argv[1] if len(sys.argv)>1 else HERE/"demo").resolve(strict=True)
from contextlib import closing
with closing(sqlite3.connect(database(root))) as db:
    initialize(db)
    if '--stages' in sys.argv[3:] and root==(HERE/'demo').resolve():
        # The release builder uses only a fresh, temporary database here.
        import tempfile,shutil,activity
        activity.sample(root)
        with tempfile.TemporaryDirectory() as sandbox:
            folder=Path(sandbox)
            for group in [('account.py',),('audit.js','gateway.ts'),('Accounts.java','Ledger.kt'),('schema.sql',)]:
                for name in group: shutil.copyfile(root/name,folder/name)
                record(db,folder)
    record(db,root)
payload = json.dumps(history(database(root),root)).replace("<",r"\u003c")
page = dashboard()
page = page.replace("Go live","Latest scan").replace("\npoll()\n","\ndata="+payload+";draw();$('status').textContent='Saved snapshot'\n")
(Path(sys.argv[2]) if len(sys.argv)>2 else HERE/"snapshot.html").write_text(page,encoding="utf8")

