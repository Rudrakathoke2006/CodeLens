"""Consume native Codex exec --json output without storing prose, patches or raw IDs."""
from pathlib import Path
import sys,json,sqlite3,subprocess,tempfile,uuid,os
from contextlib import closing
import activity as a

class Trace:
    def __init__(self,root):
        self.root=Path(root).resolve(strict=True)
        self.session=None
        self.turn=0
        self.active=False
        self.edits=[]
        self.usage=None
    def save(self,stage,key,**kwargs):
        event=dict(hook_event_name=stage,session_id=self.session,tool_use_id=key,**kwargs)
        return a.capture(self.root,'Codex',event,native=True)
    def feed(self,obj):
        if not isinstance(obj,dict):return
        kind=obj.get('type')
        if kind=='thread.started':
            sid=obj.get('thread_id')
            if not isinstance(sid,str) or not sid:return
            self.session=sid
            self.turn=0
            self.active=False
            self.save('SessionStart','start')
        elif not self.session:return
        elif kind=='turn.started':
            self.turn+=1
            self.active=True
            self.save('UserPromptSubmit','turn-'+str(self.turn))
        elif not self.active:return
        elif kind in ('item.started','item.completed'):
            item=obj.get('item')
            if not isinstance(item,dict) or not item.get('id'):return
            uid=str(self.turn)+'/'+str(item['id'])
            start=kind=='item.started'
            ok=item.get('status')=='completed'
            stage='PreToolUse' if start else ('PostToolUse' if ok else 'PostToolUseFailure')
            if item.get('type')=='file_change':
                for change in item.get('changes') or []:
                    if not isinstance(change,dict):continue
                    path=a.safe_path(self.root,change.get('path'),None)
                    if not path:continue
                    result=self.save(stage,uid+'/'+path,file_path=path,tool_name='apply_patch')
                    if not start and ok and result=='stored':self.edits.append(path)
            elif item.get('type')=='command_execution':
                self.save(stage,uid,tool_name='Shell')
        elif kind in ('turn.completed','turn.failed'):
            self.active=False
            u=obj.get('usage') or {}
            usage={}
            if kind=='turn.completed' and isinstance(u,dict):
                # Cached inputs and reasoning tokens are already included in the totals.
                if all(type(u.get(k)) is int and 0<=u[k]<=100000000 for k in ('input_tokens','output_tokens')):
                    usage=dict(id='native/'+self.session+'/'+str(self.turn),model='GPT',
                        input=u['input_tokens'],output=u['output_tokens'])
                    self.usage=[usage['input'],usage['output']]
            self.save('Stop','end-'+str(self.turn),codelens_usage=usage)

class ClientTrace:
    """Match Claude tool_use/tool_result and Cursor tool_call/started/completed."""
    def __init__(self,root,host):
        self.root=Path(root).resolve(strict=True)
        self.host=host
        self.session=None
        self.pending={}
        self.failed=False
        self.completed=False
        self.edits=[]
        self.usage=None
    def save(self,stage,key,**kwargs):
        return a.capture(self.root,self.host,dict(hook_event_name=stage,session_id=self.session,tool_use_id=key,**kwargs),native=True)
    def tool(self,uid,tool,args,stage):
        if not uid or not isinstance(args,dict):return
        path=args.get('file_path') or args.get('path')
        if tool not in ('Edit','Write','Read','Bash','Delete','MultiEdit'):return
        result=self.save(stage,uid,file_path=path,tool_name=tool)
        if result=='stored' and stage=='PostToolUse' and tool in ('Edit','Write','MultiEdit'):
            scoped=a.safe_path(self.root,path,None)
            if scoped:self.edits.append(scoped)
    def feed(self,obj):
        if not isinstance(obj,dict):return
        if obj.get('type')=='system' and obj.get('subtype')=='init':
            sid=obj.get('session_id')
            if not isinstance(sid,str) or not sid.strip():return
            if self.session or self.completed:
                self.failed=True
                return
            self.session=sid
            self.pending.clear()
            if self.session:
                self.save('SessionStart','init')
                self.save('UserPromptSubmit','request')
            return
        if obj.get('type')=='result' and (obj.get('is_error') or str(obj.get('subtype','')).startswith('error')):
            self.failed=True
        if not self.session:return
        if obj.get('session_id') not in (None,self.session):return
        if obj.get('type')=='result':
            self.completed=(obj.get('subtype')=='success' and not self.failed and not self.pending)
            self.save('Stop','result')
            self.session=None
        elif self.host=='Claude':
            blocks=(obj.get('message') or {}).get('content',[])
            for block in blocks:
                if not isinstance(block,dict):continue
                if block.get('type')=='tool_use' and block.get('id'):
                    uid=block['id']
                    args=block.get('input') or {}
                    if not isinstance(args,dict):continue
                    item=(block.get('name'),dict(file_path=args.get('file_path')))
                    self.pending[uid]=item
                    self.tool(uid,*item,'PreToolUse')
                if block.get('type')=='tool_result':
                    uid=block.get('tool_use_id')
                    if uid in self.pending:self.tool(uid,*self.pending.pop(uid),'PostToolUseFailure' if block.get('is_error') else 'PostToolUse')
        elif obj.get('type')=='tool_call':
            for key,tool in [('writeToolCall','Write'),('readToolCall','Read'),('editToolCall','Edit'),('shellToolCall','Bash')]:
                call=(obj.get('tool_call') or {}).get(key)
                if not isinstance(call,dict):continue
                result=call.get('result') or {}
                if obj.get('subtype')=='started':stage='PreToolUse'
                elif obj.get('subtype')=='completed' and isinstance(result,dict):
                    if 'error' in result or 'failure' in result:stage='PostToolUseFailure'
                    elif result.get('success') is False or result.get('success') is None:stage='PostToolUseFailure'
                    elif 'success' in result:stage='PostToolUse'
                    else:continue
                else:continue
                uid=obj.get('call_id')
                if not isinstance(uid,str) or not uid:continue
                args=call.get('args') or {}
                if not isinstance(args,dict):continue
                if stage=='PreToolUse':
                    self.pending[uid]=(tool,dict(path=args.get('path') or args.get('file_path')))
                elif uid in self.pending:
                    previous,record=self.pending.pop(uid)
                    if previous!=tool:continue
                    path=args.get('path') or args.get('file_path')
                    if path and record['path'] and path!=record['path']:continue
                    if not path:args=record
                self.tool(uid,tool,args,stage)

def consume(root,stream,host='codex'):
    trace=Trace(root) if host=='codex' else ClientTrace(root,a.HOSTS[host])
    for line in stream:
        try:obj=json.loads(line)
        except (ValueError,UnicodeError):continue
        try:trace.feed(obj)
        except (TypeError,AttributeError,KeyError,ValueError):continue
    return trace

def probe():
    with tempfile.TemporaryDirectory(prefix='native-codex-',ignore_cleanup_errors=True) as t:
        folder=Path(t).resolve()
        root=folder/'project'
        root.mkdir()
        subprocess.run(['git','init','-q'],cwd=root,check=True)
        name='proof_'+uuid.uuid4().hex[:8]+'.py'
        cmd=['codex','exec','--ephemeral','--sandbox','workspace-write','--json',
             'Use apply_patch to create only '+name+' with the one line sample = 15. Do not call MCP or run any shell commands.']
        result=subprocess.run(cmd,cwd=root,capture_output=True,timeout=150)
        prior=os.environ.get('CODELENS_DATA')
        os.environ['CODELENS_DATA']=str(folder/'receipts')
        try:
            trace=consume(root,result.stdout.splitlines())
            with closing(sqlite3.connect(a.database(root))) as db:
                a.initialize(db)
                matches=db.execute("""SELECT COUNT(*) FROM native_receipts n JOIN activity a ON n.ident=a.id
                    JOIN telemetry t ON t.ident=a.id WHERE a.stage='PostToolUse' AND a.path=? AND t.turn IS NOT NULL""",(name,)).fetchone()[0]
            file=root/name
            valid=file.is_file() and not file.is_symlink() and file.stat().st_size<256 and file.read_text().strip()=='sample = 15'
            return dict(exit=result.returncode,matched=matches,correct_file=valid,usage=trace.usage,
                verified=result.returncode==0 and matches==1 and valid)
        finally:
            if prior is None:os.environ.pop('CODELENS_DATA',None)
            else:os.environ['CODELENS_DATA']=prior

if __name__=='__main__':
    if sys.argv[1:]==['--probe']:
        report=probe()
        print(json.dumps(report))
        raise SystemExit(0 if report['verified'] else 1)
    if len(sys.argv) not in (2,3) or sys.argv[2:] and sys.argv[2] not in ('codex','claude','cursor'):raise SystemExit('Pipe JSONL into python native15.py PROJECT [codex|claude|cursor]')
    t=consume(sys.argv[1],sys.stdin.buffer,sys.argv[2] if len(sys.argv)>2 else 'codex')
    print(json.dumps(dict(stored_edits=len(t.edits),usage=t.usage)))

