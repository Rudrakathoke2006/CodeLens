"""Opt-in real client test in a new disposable folder. No global settings changes."""
from pathlib import Path
import os,sys,tempfile,subprocess,json,shutil,sqlite3,secrets
from contextlib import closing
import activity as a
from accept_host import observed

def probe(host):
    exe=shutil.which(dict(codex='codex',claude='claude',antigravity='agy',cursor='cursor-agent')[host])
    if host=='claude' and not exe:
        p=Path.home()/'.local/bin/claude.exe'
        if p.exists():exe=str(p)
    if host=='cursor' and not exe and (Path.home()/'.local/bin/agent.exe').exists():exe=str(Path.home()/'.local/bin/agent.exe')
    cli=Path(__file__).resolve().parent/'.models/cursor14/binary/dist-package'
    bundled=host=='cursor' and not exe and (cli/'index.js').is_file()
    if bundled:exe=str(cli/'node.exe')
    if not exe:return dict(host=host,status='CLI unavailable')
    with tempfile.TemporaryDirectory(prefix='codelens-accept-',ignore_cleanup_errors=True) as temp:
        root=Path(temp).resolve()/'demo'
        root.mkdir()
        subprocess.run(['git','init','-q'],cwd=root,check=True)
        target=root/a.FILES[host]
        target.parent.mkdir(parents=True,exist_ok=True)
        config=a.config(root,host)
        target.write_text(json.dumps(config),encoding='utf8')
        name='accept_'+secrets.token_hex(4)+'.py'
        prompt='Create only '+name+' in the current folder containing only the line sample = 13. Use a file edit tool. Do not run shell commands. Stop after the edit.'
        command={'codex':['exec','--ephemeral','--sandbox','workspace-write',prompt],
            'claude':['-p',prompt,'--tools','Write','--allowedTools','Write','--max-turns','2'],
            'cursor':['-p',prompt],'antigravity':['--sandbox','--print-timeout','75s','--print','Use a file writing tool to create a file in the current directory named '+name+' containing only sample = 13. Do not use the terminal. If blocked describe the issue.']}[host]
        if bundled:command.insert(0,str(cli/'index.js'))
        os.environ['CODELENS_DATA']=str(Path(temp)/'history')
        if host=='codex':
            # Explicit MCP wiring applies only to this process. Project hooks can require separate review.
            prefix='mcp_servers.codelens.'
            config={'command':sys.executable,'args':['-I',str(Path(__file__).resolve().with_name('agent_mcp.py')),str(root)],'env.CODELENS_DATA':os.environ['CODELENS_DATA']}
            extra=[x for key,value in config.items() for x in ['-c',prefix+key+'='+json.dumps(value)]]
            command=command[:-1]+extra+[prompt+' After a successful edit only, call the codelens record_event MCP tool once with host codex, session isolated, id edit1, kind edit, path '+name+'.']
        with closing(sqlite3.connect(a.database(root))) as db:
            a.initialize(db)
            try:
                run=subprocess.run([exe,*command],cwd=root,capture_output=True,timeout=105)
                status=str(run.returncode)
                msg=(run.stdout+run.stderr).lower()
                for token in (b'not logged in',b'authentication',b'login required',b'sign in',b'not trusted',b'permission denied',b'unknown flag',b'rate limit',b'not authenticated',b'not signed in',b'api key',b'not authorized'):
                    if token in msg:status+=' '+token.decode()
            except subprocess.TimeoutExpired:status='timeout'
            file=root/name
            edit=not file.is_symlink() and file.is_file() and file.stat().st_size<256 and file.read_text(encoding='utf-8-sig').strip()=='sample = 13'
            hook=observed(db,a.HOSTS[host],0,name)
            mcp=host=='codex' and bool(db.execute("select 1 from activity where origin='Codex' and path=? and tool='Edit' and session=? and id not in (select ident from hook_receipts)",(name,a.digest('isolated')[:10])).fetchone())
            stages=db.execute('select stage,tool from activity inner join hook_receipts on activity.id=ident').fetchall()
            return dict(host=host,status=status,file=edit,matched=hook,events=stages,mcp=mcp,verified=edit and (hook or mcp))
if __name__=='__main__':
    for host in sys.argv[1:]:
        print(json.dumps(probe(host)),flush=True)



