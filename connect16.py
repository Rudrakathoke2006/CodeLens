"""Local Claude Code / Cursor Agent readiness and native event receiver."""
import threading,re
import argparse,json,os,shutil,subprocess,sys,tempfile,uuid
from pathlib import Path
from native15 import consume

def configured_client(host,value):
    p=Path(value)
    if not p.is_absolute() or not p.is_file():return []
    if p.name=='index.js' and host=='cursor':
        node=p.with_name('node.exe')
        return [str(node),str(p)] if node.is_file() else []
    if os.name=='nt' and p.suffix.lower()!='.exe':return []
    return [str(p)] if os.access(p,os.X_OK) else []

def client(host):
    home=Path.home()
    if host=='claude':
        candidates=[home/'.local/bin/claude.exe',home/'.local/bin/claude']
        exe=shutil.which('claude')
    else:
        candidates=[home/'.local/bin/cursor-agent',home/'.local/bin/agent.exe',home/'.local/bin/cursor-agent.exe']
        exe=shutil.which('cursor-agent')
    for p in candidates:
        if p.is_file():return [str(p)]
    if exe:return [exe]
    if host=='cursor':
        folder=Path(__file__).resolve().parent/'.models/cursor14/binary/dist-package'
        if (folder/'node.exe').is_file() and (folder/'index.js').is_file():
            return [str(folder/'node.exe'),str(folder/'index.js')]
    return []

def status(host,cmd):
    if not cmd:return 'missing'
    try:
        args=['auth','status','--json'] if host=='claude' else ['status']
        r=subprocess.run(cmd+args,capture_output=True,timeout=25)
        if host=='claude':
            logged=json.loads(r.stdout)['loggedIn']
            return 'ready' if logged is True and r.returncode==0 else 'signed out'
        s=(r.stdout+r.stderr).decode('utf8','replace').lower()
        s=re.sub(r'\x1b\[[0-9;]*m','',s)
        if any(t in s for t in ('unauthenticated','signed out','not logged','not authenticated','login required','sign in','log in to')):return 'signed out'
        return 'ready' if r.returncode==0 and ('logged in' in s or 'authenticated' in s) else 'unknown'
    except (ValueError,KeyError,TypeError,OSError,subprocess.TimeoutExpired):return 'unknown'

def invoke(host,cmd,root,prompt,timeout=None):
    args=['-p',prompt,'--output-format','stream-json']
    if host=='claude':args+=['--verbose']
    if prompt.lstrip().startswith('-'):raise ValueError('Start the task with a word')
    if any(c in prompt for c in '\r\n') or not prompt.strip():raise ValueError('Use one nonempty line')
    if Path(cmd[0]).suffix.lower() in ('.cmd','.bat'):
        raise ValueError('Use Native Stream Setup for a shell wrapper')
    with subprocess.Popen(cmd+args,cwd=root,stdout=subprocess.PIPE,stdin=subprocess.DEVNULL) as proc:
        expired=threading.Event()
        def cancel():
            if proc.poll() is None:
                expired.set()
                proc.kill()
        timer=threading.Timer(timeout,cancel) if timeout else None
        if timer:timer.start()
        try:
            stream=consume(root,proc.stdout,host)
            code=proc.wait()
            if expired.is_set():return 124,[]
            if not code and not stream.failed and not stream.completed:
                return 125,stream.edits
            return code or int(stream.failed),stream.edits
        finally:
            if timer:timer.cancel()
            if proc.poll() is None:proc.kill()

def probe(host,cmd):
    with tempfile.TemporaryDirectory(prefix='lens-probe-',ignore_cleanup_errors=True) as tmp:
        folder=Path(tmp).resolve()
        root=folder/'test'
        root.mkdir()
        name='check_'+uuid.uuid4().hex[:8]+'.py'
        previous=os.environ.get('CODELENS_DATA')
        os.environ['CODELENS_DATA']=str(folder/'records')
        try:
            code,edits=invoke(host,cmd,root,'Create only '+name+' containing only sample = 16 with a file editor tool. Do not run commands.',timeout=150)
            p=root/name
            ok=p.is_file() and not p.is_symlink() and p.stat().st_size<256 and p.read_text(encoding='utf-8-sig').strip()=='sample = 16'
            return dict(host=host,exit=code,file=ok,receipt=name in edits,passed=code==0 and ok and name in edits)
        finally:
            if previous is None:os.environ.pop('CODELENS_DATA',None)
            else:os.environ['CODELENS_DATA']=previous

def main():
    p=argparse.ArgumentParser()
    p.add_argument('host',choices=['claude','cursor'])
    p.add_argument('action',choices=['status','login','probe','login-probe','run','editor'],nargs='?',default='status')
    p.add_argument('--project',type=Path)
    p.add_argument('--client',type=Path)
    opts=p.parse_args()
    if opts.action=='editor':
        if not opts.project or not opts.project.is_dir():p.error('Choose a trusted --project directory')
        import verify21
        return verify21.monitor(opts.project,opts.host)
    cmd=configured_client(opts.host,opts.client) if opts.client else client(opts.host)
    if not cmd:print('Install the official agent CLI or check its absolute executable path in CodeLens settings.');return 2
    if opts.action in ('login','login-probe'):
        code=subprocess.call(cmd+(['auth','login'] if opts.host=='claude' else ['login']))
    if opts.action in ('login','login-probe') and (code or opts.action=='login'):return code
    state=status(opts.host,cmd)
    print(opts.host,state,flush=True)
    if opts.action=='status':return 0 if state=='ready' else 2
    if state!='ready':
        print('Resolve sign-in in the official client, then retry.')
        return 2
    if opts.action in ('probe','login-probe'):
        result=probe(opts.host,cmd)
        print(json.dumps(result))
        if result['exit']==124:print('Probe timed out after 150 seconds.')
        elif result['exit']==125:print('Incomplete stream. A successful final result and closed tool calls are required.')
        elif result['exit']:print('Agent reported an error. Check account access and file permissions.')
        elif not result['file']:print('Expected file content missing. Verify the client permits this edit.')
        elif not result['receipt']:print('File found without matching completion event. Check stream format.')
        return 0 if result['passed'] else 1
    if not opts.project or not opts.project.is_dir():p.error('Choose a trusted --project directory')
    code,changes=invoke(opts.host,cmd,opts.project.resolve(),input('Task to send to the agent > '))
    if code==125:print('Incomplete agent stream. Check the project before retrying.')
    print('Recorded edits',len(changes))
    return code

if __name__=='__main__':sys.exit(main())
