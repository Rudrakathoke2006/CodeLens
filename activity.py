"""Local agent adapters. Never persist the entire input payload."""
import hashlib
import json
import os
import sqlite3
import sys
import uuid
from contextlib import closing
from pathlib import Path

HOSTS = {'codex':'Codex','cursor':'Cursor','antigravity':'Antigravity','claude':'Claude'}
FILES = {'codex':'.codex/hooks.json','cursor':'.cursor/hooks.json',
         'antigravity':'.agents/hooks.json','claude':'.claude/settings.local.json'}
STAGES = ['SessionStart','UserPromptSubmit','PreToolUse','PostToolUse','Stop']
TOOLS = {'Read':'Read','Write':'Write','Edit':'Edit','MultiEdit':'Edit','Bash':'Shell',
         'Glob':'Search','Grep':'Search','NotebookEdit':'Edit','Save':'Save',
         'apply_patch':'Patch','read_file':'Read','write_file':'Write','edit_file':'Edit','run_command':'Shell','view_file':'Read','write_to_file':'Write',
         'replace_file_content':'Edit','multi_replace_file_content':'Edit','grep_search':'Search',
         'Shell':'Shell','ReadFile':'Read','StrReplace':'Edit','WriteFile':'Write','Delete':'Delete',
         'LS':'List','WebSearch':'Search','execute_command':'Shell'}

def digest(value):
    return hashlib.sha256(str(value).encode()).hexdigest()

def database(root):
    base = Path(os.environ.get("CODELENS_DATA", Path(__file__).parent/".history"))
    base.mkdir(exist_ok=True, parents=True)
    return base/(digest(root.resolve())+".sqlite")

def initialize(db):
    version=db.execute('PRAGMA user_version').fetchone()[0]
    if version>13:raise ValueError('A newer CodeLens database requires a newer runtime')
    db.execute("""CREATE TABLE IF NOT EXISTS activity(
        id INTEGER PRIMARY KEY, stamp DEFAULT CURRENT_TIMESTAMP,
        origin TEXT, stage TEXT, tool TEXT, path TEXT, session TEXT, token TEXT UNIQUE)""")
    db.execute("CREATE TABLE IF NOT EXISTS preferences(name TEXT PRIMARY KEY,value INTEGER)")

    db.execute("""CREATE TABLE IF NOT EXISTS telemetry(
      ident INTEGER PRIMARY KEY,turn INTEGER,choice TEXT,reason TEXT,model TEXT,inp INTEGER,out INTEGER,receipt TEXT UNIQUE,simulation INTEGER)""")
    db.execute("CREATE INDEX IF NOT EXISTS session_order ON activity(origin,session,id)")

    db.execute("CREATE TABLE IF NOT EXISTS hook_receipts(ident INTEGER PRIMARY KEY)")
    db.execute("CREATE TABLE IF NOT EXISTS native_receipts(ident INTEGER PRIMARY KEY)")
    if version<13:db.execute("PRAGMA user_version=13")

def paused(db):
    return bool(db.execute("SELECT 1 FROM preferences WHERE name='pause' AND value=1").fetchone())

def safe_path(root,raw,cwd):
    if not isinstance(raw,str) or not raw or len(raw)>1000 or raw.startswith(('\\\\','//')): return ''
    try:
        directory=Path(cwd or root)
        if not directory.is_absolute(): directory=root/directory
        if str(directory).startswith(('\\\\','//')): return ''
        candidate=(directory/raw).resolve()
        if candidate.is_relative_to(root) and candidate.suffix.lower() in ('.py','.js','.jsx','.ts','.tsx','.java','.kt','.go','.sql','.rs'):
            rel=candidate.relative_to(root)
            if not any(p.startswith('.') for p in rel.parts): return rel.as_posix()
    except (OSError,ValueError,RuntimeError): pass
    return ''

def normalize(root,origin,event):
    if not isinstance(event,dict) or origin not in (*HOSTS.values(),'VS Code','Demo'):
        raise ValueError('Invalid source')
    stage=event.get('hook_event_name') or event.get('hookEventName') or ''
    stage=stage[:1].upper()+stage[1:]
    if stage=='BeforeSubmitPrompt': stage='UserPromptSubmit'
    if stage not in (['Save'] if origin=='VS Code' else STAGES+['PostToolUseFailure','AfterFileEdit','SessionEnd']):
        raise ValueError('Unsupported event')
    call=event.get('toolCall') or {}
    args=call.get('args') or event.get('tool_input') or {}
    if not isinstance(args,dict): args={}
    name=call.get('name') or event.get('tool_name') or ''
    tool=TOOLS.get(name,'MCP' if name.startswith(('mcp__','MCP:')) else 'Other')
    if stage=='AfterFileEdit': tool='Edit'
    if stage in ('SessionStart','SessionEnd','Stop','UserPromptSubmit'): tool=''
    raw=event.get('file_path') or next((args.get(k) for k in ('file_path','path','Path','TargetFile','AbsolutePath','target_file','filePath') if args.get(k)),None)
    if name=='apply_patch' and not raw:
        # Accept only one unambiguous file header. Never persist diff contents.
        import re
        patch=args.get('patch') or args.get('input') or event.get('tool_input')
        if isinstance(patch,str) and patch.startswith('*** Begin Patch'):
            paths=re.findall(r'^\*\*\* (?:Add|Update|Delete) File: (.+)$',patch,re.M)
            if len(paths)==1:raw=paths[0].strip()
    path=safe_path(root,raw,event.get('cwd')) if tool else ''
    sid=event.get('session_id') or event.get('conversation_id') or event.get('conversationId')
    session=digest(sid)[:10] if sid else ''
    uid=call.get('id') or event.get('tool_use_id') or event.get('tool_call_id')
    token=digest(json.dumps([origin,stage,session,uid,path if stage=='AfterFileEdit' else ''])) if uid else None
    return origin,stage,tool,path,session,token

CHOICES=['PostgreSQL','SQLite','MongoDB','Python','Go','TypeScript','FastAPI','Django','Express','Redis','JWT','REST','GraphQL']
REASONS=['Transactions','Embedded deployment','Concurrency','Type checking','Team experience','Low latency','API contracts','Simplicity','Interoperability']
MODELS=['GPT','Claude','Gemini','Local','Other']

def details(db,ident,values,event,simulation):
    origin,stage,tool,path,session,_=values
    turn=None
    if session:
        row=db.execute("""SELECT id,stage FROM activity WHERE origin=? AND session=? AND id<?
            AND stage IN ('UserPromptSubmit','SessionStart','SessionEnd','Stop') ORDER BY id DESC LIMIT 1""",(origin,session,ident)).fetchone()
        if row and row[1]=='UserPromptSubmit':
            turn=row[0]
    decision=event.get('codelens_decision')
    choice=reason=None
    if isinstance(decision,dict) and decision.get('choice') in CHOICES and decision.get('reason') in REASONS:
        choice,reason=decision['choice'],decision['reason']
    usage=event.get('codelens_usage')
    model=inp=out=receipt=None
    if isinstance(usage,dict) and isinstance(usage.get('id'),str) and usage['id'].strip():
        a,b=usage.get('input'),usage.get('output')
        if all(type(n) is int and 0<=n<=100000000 for n in (a,b)):
            receipt=digest([origin,usage['id']])
            model=usage.get('model') if usage.get('model') in MODELS else 'Other'
            if not db.execute('SELECT 1 FROM telemetry WHERE receipt=?',(receipt,)).fetchone():
                inp,out=a,b
            else:
                receipt=model=None
    db.execute('INSERT INTO telemetry VALUES(?,?,?,?,?,?,?,?,?)',(ident,turn,choice,reason,model,inp,out,receipt,int(simulation)))

def pulse(db):
    import datetime,calendar
    now=datetime.datetime.now(datetime.timezone.utc)
    groups=[dict(row) for row in db.execute("""SELECT origin,model,sum(inp) AS incoming,sum(out) AS outgoing,count(*) AS reports
        FROM telemetry JOIN activity ON activity.id=telemetry.ident
        WHERE receipt IS NOT NULL AND simulation=0 AND stamp>=date('now','start of month')
        GROUP BY origin,model""")]
    total=sum(x['incoming']+x['outgoing'] for x in groups)
    days=calendar.monthrange(now.year,now.month)[1]
    return dict(groups=groups,month=now.strftime('%Y-%m'),days=now.day,total=total if groups else None,
        projected=round(total*days/now.day) if groups else None)

def sample(root):
    for host,origin in HOSTS.items():
        sid=uuid.uuid4().hex
        for stage in ['UserPromptSubmit','PreToolUse','PostToolUse']:
            event=dict(session_id=sid,hook_event_name=stage,tool_name='Edit',file_path='payments.py')
            if stage=='PostToolUse':
                event.update(codelens_decision=dict(choice='PostgreSQL',reason='Transactions'),
                    codelens_usage=dict(id=sid,input=320,output=85,model='Other'))
            capture(root,origin,event,True)


def capture(root,origin,event,simulation=False,hook=False,native=False):
    values=normalize(root,origin,event)
    if simulation: values=('Demo · '+origin,*values[1:-1],None)
    with closing(sqlite3.connect(database(root),timeout=8)) as db,db:
        initialize(db)
        db.execute("BEGIN IMMEDIATE")
        if not paused(db):
            if os.getenv("CODELENS_HIDE_PATHS")=="1":
                values=(*values[:3],"",*values[4:])
            cur=db.execute('INSERT OR IGNORE INTO activity(origin,stage,tool,path,session,token) VALUES(?,?,?,?,?,?)',values)
            if not cur.rowcount:return 'duplicate'
            if native and not simulation:db.execute("INSERT INTO native_receipts VALUES(?)",(cur.lastrowid,))
            if hook and not simulation:db.execute("INSERT INTO hook_receipts VALUES(?)",(cur.lastrowid,))
            details(db,cur.lastrowid,values,event,simulation)
            return 'stored'
        return 'paused'

def config(root,host):
    args=[sys.executable,'-I',str(Path(__file__).resolve()),str(root),host]
    if any(any(c in arg for c in '"$' + chr(96) + '%\r\n!') for arg in args):
        raise ValueError('Use paths without shell expansions')
    command=' '.join('"'+a.replace(os.sep,'/')+'"' for a in args)
    stages=list(STAGES)
    if host=='cursor':
        return {'version':1,'hooks':{key:[{'command':command}] for key in
                ['sessionStart','postToolUse','postToolUseFailure','afterFileEdit','stop']}}
    if host=='claude': stages+=['PostToolUseFailure','SessionEnd']
    if host=='antigravity': stages=['SessionStart','PreToolUse','PostToolUse']
    hooks={s:[{'hooks':[{'type':'command','command':command}]}] for s in stages}
    if host=='antigravity':
        hooks['SessionStart']=[{'type':'command','command':command}]
        for key in ('PreToolUse','PostToolUse'):
            hooks[key][0]['matcher']='.*'
    return {'codelens' if host=='antigravity' else 'hooks':hooks}

def install_hooks(root,host):
    if host not in ('claude','cursor'):raise ValueError('Unsupported client')
    root=root.resolve(strict=True)
    destination=root/FILES[host]
    parent=destination.parent
    if parent.is_symlink() or parent.is_junction():raise ValueError('Linked settings folder')
    parent.mkdir(exist_ok=True)
    if parent.resolve()!=parent:raise ValueError('Unexpected settings path')
    content=json.dumps(config(root,host),indent=2)+'\n'
    with destination.open('x',encoding='utf8',newline='\n') as file:
        file.write(content)
    return destination

def refresh_hooks(root,host):
    """Replace only a complete unmodified generated config from an older VSIX."""
    import re,tempfile
    if host not in ('claude','cursor'):raise ValueError('Unsupported client')
    root=root.resolve(strict=True)
    path=root/FILES[host]
    if path.parent.is_symlink() or path.parent.is_junction() or path.is_symlink() or path.resolve()!=path:
        raise ValueError('Linked settings are not supported')
    if not path.is_file() or path.stat().st_size>1048576:raise ValueError('Check settings size')
    raw=path.read_bytes()
    expected=json.dumps(config(root,host),indent=2)+'\n'
    existing=raw.decode('utf-8-sig').replace('\r\n','\n')
    if existing==expected:return False
    pattern=r'/codelens-student\.build-explorer-local-\d+\.\d+\.\d+(?:-win32-x64)?/activity\.py'
    def normalize(value):
        return re.sub(pattern,'/CodeLensVersion/activity.py',value,flags=re.I)
    if not re.search(pattern,existing,re.I) or normalize(existing)!=normalize(expected):
        raise ValueError('Custom settings preserved. Manually merge only CodeLens entries.')
    backup=path.with_name(path.name+'.codelens-'+uuid.uuid4().hex+'.bak')
    with backup.open('xb') as out:out.write(raw)
    temp=None
    try:
        with tempfile.NamedTemporaryFile(dir=path.parent,delete=False) as f:
            temp=Path(f.name)
            f.write(expected.encode('utf8'))
        if path.is_symlink() or path.read_bytes()!=raw:raise ValueError('Settings changed. Retry.')
        os.replace(temp,path)
    finally:
        if temp:temp.unlink(missing_ok=True)
    return True

def simulate(root):
    for host,origin in HOSTS.items():
        sid=uuid.uuid4().hex
        for stage in ('PreToolUse','PostToolUseFailure' if host=='cursor' else 'PostToolUse'):
            event=dict(session_id=sid,hook_event_name=stage,tool_name='Edit',tool_input={'file_path':'payments.py'},tool_use_id=sid)
            if host=='antigravity':
                event=dict(conversationId=sid,hookEventName=stage,toolCall=dict(id=sid,name='view_file',args={'AbsolutePath':'schema.sql'}))
            if host=='codex': event.update(tool_name='apply_patch',tool_input={})
            if host=='cursor':
                event.update(hook_event_name='sessionStart' if stage=='PreToolUse' else 'postToolUseFailure',conversation_id=sid,tool_name='Shell',tool_input={})
            capture(root,origin,event,True)

if __name__=='__main__':
    root=Path(sys.argv[1]).resolve(strict=True)
    action=sys.argv[2] if len(sys.argv)>2 else 'claude'
    if action=='--refresh-hooks':
        try:print('Updated' if refresh_hooks(root,sys.argv[3]) else 'Already current')
        except (ValueError,OSError) as error:sys.exit(str(error))
    elif action=='--install-hooks':
        try:install_hooks(root,sys.argv[3])
        except FileExistsError:sys.exit('Settings already exist. Use the preview to merge them manually.')
        except (ValueError,OSError) as error:sys.exit('Unable to create settings: '+str(error))
    elif action=='--config':
        host=sys.argv[3].lower()
        print(json.dumps(config(root,host),indent=2))
    elif action in ('--pause','--resume'):
        with closing(sqlite3.connect(database(root))) as db,db:
            initialize(db)
            db.execute("INSERT OR REPLACE INTO preferences VALUES('pause',?)",(int(action=='--pause'),))
    elif action=='--pulse-demo': sample(root)
    elif action=='--demo': simulate(root)
    else:
        try:
            event=json.loads(sys.stdin.buffer.read(4194304))
            capture(root,HOSTS[action],event,hook=True)
        except Exception:
            print('CodeLens skipped event',file=sys.stderr)
        if action in ('cursor','antigravity'): print('{}')




