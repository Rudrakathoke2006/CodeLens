"""Observe a manually initiated real editor session. This never launches an agent."""
import argparse,sqlite3,time,json,secrets
from contextlib import closing
from pathlib import Path
import activity as a

def observed(db,origin,start,name):
    return bool(db.execute("""select 1 from hook_receipts h join activity a on h.ident=a.id
        where origin=? and id>? and path=? and stage in ('AfterFileEdit','PostToolUse')
        and tool in ('Write','Edit','Patch')""",(origin,start,name)).fetchone())

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('project',type=Path)
    parser.add_argument('host',choices=a.HOSTS)
    opts=parser.parse_args()
    root=opts.project.resolve(strict=True)
    name='accept_'+secrets.token_hex(4)+'.py'
    with closing(sqlite3.connect(a.database(root))) as db:
        a.initialize(db)
        start=db.execute('select coalesce(max(id),0) from activity').fetchone()[0]
        print('In the configured agent ask it to create',name,'in the test project with one line: sample = 13',flush=True)
        end=time.monotonic()+180
        while time.monotonic()<end:
            file=root/name
            if observed(db,a.HOSTS[opts.host],start,name) and not file.is_symlink() and file.is_file() and file.stat().st_size<256 and file.read_text(encoding='utf-8-sig').strip()=='sample = 13':
                print(json.dumps(dict(host=opts.host,verified='matching hook and file',time=time.time())))
                break
            time.sleep(1)
        else:raise SystemExit('Inconclusive. Check path availability, hook settings, storage and capture permissions.')
