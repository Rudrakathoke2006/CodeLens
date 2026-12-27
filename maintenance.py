"""Offline maintenance. Back up before applying retention. Recovery never replaces a file."""
import argparse,json,sqlite3
from contextlib import closing
from pathlib import Path
from activity import initialize,database

def check(db):
    if db.execute('PRAGMA integrity_check').fetchone()[0]!='ok':
        raise ValueError('Integrity check failed')
    db.execute('SELECT id,origin FROM activity LIMIT 1')
    return db.execute('PRAGMA user_version').fetchone()[0]

def copy_verified(source,destination):
    source=Path(source).resolve(strict=True)
    target=Path(destination)
    with closing(sqlite3.connect(source.as_uri()+'?mode=ro',uri=True)) as src:
        check(src)
        target.touch(exist_ok=False)
        with closing(sqlite3.connect(target)) as dest:
            src.backup(dest)
            initialize(dest)
            return check(dest)

def prune(db,days,apply=False):
    if type(days)!=int or not 1<=days<=3650:raise ValueError('Use 1 to 3650 days')
    tables={x[0] for x in db.execute("SELECT name FROM sqlite_master WHERE type='table'")}
    limit=db.execute("SELECT datetime('now',?)",('-'+str(days)+' days',)).fetchone()[0]
    with db:
        db.execute('BEGIN IMMEDIATE')
        stale='SELECT id FROM activity WHERE stamp<?'
        counts={'activity':db.execute('SELECT count(*) FROM activity WHERE stamp<?',(limit,)).fetchone()[0]}
        if 'scans' in tables:
            condition='stamp<? AND id<>(SELECT max(id) FROM scans)'
            counts['scans']=db.execute('SELECT count(*) FROM scans WHERE '+condition,(limit,)).fetchone()[0]
            if apply:db.execute('DELETE FROM scans WHERE '+condition,(limit,))
        if 'vectors' in tables:
            counts['vectors']=db.execute('SELECT count(*) FROM vectors').fetchone()[0]
            if apply:db.execute('DELETE FROM vectors')
        if apply:
            db.execute('UPDATE telemetry SET turn=NULL WHERE turn IN ('+stale+')',(limit,))
            db.execute('DELETE FROM telemetry WHERE ident IN ('+stale+')',(limit,))
            db.execute('DELETE FROM native_receipts WHERE ident IN ('+stale+')',(limit,))
            db.execute('DELETE FROM hook_receipts WHERE ident IN ('+stale+')',(limit,))
            db.execute('DELETE FROM activity WHERE stamp<?',(limit,))
    return counts

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('project',type=Path)
    parser.add_argument('--backup',type=Path)
    parser.add_argument('--recover-from',type=Path)
    parser.add_argument('--into',type=Path)
    parser.add_argument('--days',type=int)
    parser.add_argument('--apply',action='store_true')
    args=parser.parse_args()
    if args.recover_from:
        if not args.into:parser.error('Choose a new storage folder using --into')
        args.into.mkdir(parents=True,exist_ok=False)
        print('Recovered schema',copy_verified(args.recover_from,args.into/database(args.project).name))
    else:
        file=database(args.project).resolve(strict=True)
        if args.apply and not (args.backup and args.days):parser.error('Supply --days and a fresh --backup')
        if args.backup:print('Verified backup schema',copy_verified(file,args.backup))
        with closing(sqlite3.connect(file)) as db:
            initialize(db)
            print('Schema',check(db))
            if args.days:print('Removed' if args.apply else 'Would remove',prune(db,args.days,args.apply))

