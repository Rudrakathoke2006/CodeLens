"""Project-scoped stdio MCP server. Run using python -I agent_mcp.py PROJECT."""
import sys,json,sqlite3
from pathlib import Path
from contextlib import closing
sys.path.insert(0,str(Path(__file__).resolve().parent))
import activity as a

def schema(fields,required):
    return dict(type='object',properties=fields,required=required,additionalProperties=False)

text=dict(type='string',minLength=1,maxLength=500)
number=dict(type='integer',minimum=0,maximum=100000000)
fields=dict(host=dict(type='string',enum=list(a.HOSTS)),session=text,id=text,
    kind=dict(type='string',enum=['prompt','edit','decision','usage']),path=text,
    choice=dict(type='string',enum=a.CHOICES),reason=dict(type='string',enum=a.REASONS),
    model=dict(type='string',enum=a.MODELS),input=number,output=number)
tools=[dict(name='record_event',description='Record a prompt marker, file edit, structured decision or unique incremental usage receipt. Never estimate token usage or send raw prompt text.',
    inputSchema=schema(fields,['host','session','id','kind'])),
    dict(name='project_brief',description='Get a bounded local activity summary with reported decisions and usage.',inputSchema=schema({},[]))]

def record(root,args):
    for k,v in args.items():
        spec=fields[k]
        if spec==number:
            if type(v) is not int or not 0<=v<=100000000: raise ValueError()
        elif not isinstance(v,str) or not 0<len(v.strip())<=500 or ('enum' in spec and v not in spec['enum']):
            raise ValueError()
    kind=args['kind']
    e=dict(session_id=args['session'],tool_use_id=args['id'],hook_event_name='PostToolUse',tool_name='MCP:receipt')
    if kind=='prompt': e.update(hook_event_name='UserPromptSubmit')
    elif kind=='edit':
        path=a.safe_path(root,args['path'],None)
        if not path: raise ValueError()
        e.update(file_path=path,tool_name='Edit')
    elif kind=='decision':e.update(codelens_decision={k:args[k] for k in ('choice','reason')})
    else:e.update(codelens_usage={k:args[k] for k in ('model','input','output','id')})
    return a.capture(root,a.HOSTS[args['host']],e)

def brief(root):
    with closing(sqlite3.connect(a.database(root))) as db:
        a.initialize(db)
        db.row_factory=sqlite3.Row
        items=[dict(r) for r in db.execute("""SELECT origin,stage,tool,path,choice,reason,count(*) occurrences
         FROM (SELECT * FROM activity ORDER BY id DESC LIMIT 100) LEFT JOIN telemetry ON id=ident
         GROUP BY origin,stage,tool,path,choice,reason ORDER BY max(id) DESC LIMIT 12""")]
        return dict(recent=items,usage=a.pulse(db),paused=a.paused(db))

def reply(root,msg):
    if not isinstance(msg,dict) or msg.get('jsonrpc')!='2.0':
        return dict(jsonrpc='2.0',id=None,error=dict(code=-32600,message='Invalid request'))
    if 'id' not in msg:return
    result=dict(jsonrpc='2.0',id=msg['id'])
    op=msg.get('method')
    if op=='initialize':
        v=msg.get('params',{}).get('protocolVersion')
        result['result']=dict(protocolVersion=v if v in ('2024-11-05','2025-03-26','2025-06-18','2025-11-25') else '2025-06-18',
            capabilities={'tools':{}},serverInfo=dict(name='codelens',version='0.16.0'))
    elif op=='ping':result['result']={}
    elif op=='tools/list':result['result']=dict(tools=tools)
    elif op=='tools/call':
        try:
            p=msg['params']
            args=p.get('arguments',{})
            if p['name']=='record_event': value=record(root,args)
            elif p['name']=='project_brief' and not args:value=brief(root)
            else:raise ValueError()
            result['result']=dict(content=[dict(type='text',text=json.dumps(value))])
        except (KeyError,TypeError,ValueError,sqlite3.Error,AttributeError):
            result['result']=dict(isError=True,content=[dict(type='text',text='Check event fields or project availability')])
    else:result['error']=dict(code=-32601,message='Method not found')
    return result

if __name__=='__main__':
    root=Path(sys.argv[1]).resolve(strict=True)
    if not root.is_dir():raise SystemExit(1)
    for line in sys.stdin.buffer:
        try:out=reply(root,json.loads(line))
        except Exception:out=dict(jsonrpc='2.0',id=None,error=dict(code=-32700,message='Invalid input'))
        if out:print(json.dumps(out),flush=True)



