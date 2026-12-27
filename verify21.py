"""Observe a single new IDE edit without needing a separate CLI login."""
import uuid,sqlite3,json,time
from pathlib import Path
from contextlib import closing
import activity

def setup(root,host):
    path=root/activity.FILES[host]
    if path.is_symlink() or path.parent.is_symlink() or path.parent.is_junction():return 'linked'
    if not path.is_file():return 'missing'
    try:
        if path.stat().st_size>1048576:return 'too large'
        hooks=json.loads(path.read_text(encoding='utf-8-sig'))['hooks']
        expected=activity.config(root,host)['hooks']
        key='afterFileEdit' if host=='cursor' else 'PostToolUse'
        return 'configured' if expected[key][0] in hooks[key] else 'check hook path or version'
    except (TypeError,KeyError,ValueError,OSError):return 'check configuration'

def begin(root,host):
    with closing(sqlite3.connect(activity.database(root))) as db:
        activity.initialize(db)
        if activity.paused(db):raise ValueError('Recording paused. Resume first.')
        start=db.execute('SELECT coalesce(max(id),0) FROM activity').fetchone()[0]
    name='codelens_check_'+uuid.uuid4().hex[:12]+'.py'
    if (root/name).exists():raise FileExistsError(name)
    return start,name

def verify(root,host,start,name):
    path=root/name
    try:
        valid=path.is_file() and not path.is_symlink() and path.stat().st_size<256 and path.read_text(encoding='utf-8-sig').strip()=='probe = 21'
    except (OSError,UnicodeError):valid=False
    with closing(sqlite3.connect(activity.database(root))) as db:
        receipt=db.execute("""SELECT 1 FROM activity a JOIN hook_receipts h ON h.ident=a.id
            WHERE a.id>? AND a.origin=? AND a.path=? AND a.stage IN ('PostToolUse','AfterFileEdit')
            AND a.tool IN ('Write','Edit') LIMIT 1""",(start,activity.HOSTS[host],name)).fetchone()
    return dict(file=valid,receipt=bool(receipt),passed=bool(valid and receipt))

def monitor(root,host):
    root=root.resolve(strict=True)
    state=setup(root,host)
    print('Edit hook:',state)
    if state!='configured':
        print('Check Agent Tracking Setup and restart the provider. Keep existing settings.')
        return 2
    start,name=begin(root,host)
    print('In the selected IDE agent, request this task. This may use account credits.')
    print('Create '+name+' at the project root containing only probe = 21. Use your file editing tool.')
    print('Waiting up to 180 seconds. Review and remove the temporary file afterwards.',flush=True)
    until=time.monotonic()+180
    while True:
        result=verify(root,host,start,name)
        if result['passed'] or time.monotonic()>=until:break
        time.sleep(1)
    print(json.dumps(result))
    if not result['receipt']:print('No matching hook. Check workspace, permissions, path redaction and event settings.')
    if not result['file']:print('File content or location did not match.')
    return 0 if result['passed'] else 1
