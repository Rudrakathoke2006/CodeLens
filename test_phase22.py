import json,sqlite3,tempfile,unittest,os
from pathlib import Path
from contextlib import closing
from unittest.mock import patch
import activity,semantic20,live

class Phase22(unittest.TestCase):
    def test_intent(self):
        for q in ['Convert a source image to bytes','What extracts a column?','Find a helper']:
            self.assertTrue(semantic20.eligible(q),q)
        for q in ['Which route creates new users?','Who calls helper?','Why was this used?','Which SQL tables are imported?','Where is sqlite used?']:
            self.assertFalse(semantic20.eligible(q),q)
    def test_same_inputs(self):
        a,b=[json.loads(Path(f+'22.json').read_text()) for f in ('baseline','results')]
        for k,counts in [('local',(4,12)),('minilm',(7,14))]:
            self.assertEqual(a[k]['sources'],b[k]['sources'])
            self.assertEqual(len(b[k]['rows']),24)
            for old,new in zip(a[k]['rows'],b[k]['rows']):
                for field in ('q','name','path','line'):self.assertEqual(old[field],new[field])
            self.assertEqual(tuple(sum(row['hit'] for row in x[k]['rows']) for x in (a,b)),counts)
    def upgrade(self,host):
        with tempfile.TemporaryDirectory() as t:
            root=Path(t).resolve()
            def plugin(v):return str(root/('codelens-student.build-explorer-local-0.'+v+'.0-win32-x64')/'activity.py')
            with patch.object(activity,'__file__',plugin('21')):
                path=activity.install_hooks(root,host)
                old=path.read_bytes()
            with patch.object(activity,'__file__',plugin('22')):
                self.assertTrue(activity.refresh_hooks(root,host))
                self.assertFalse(activity.refresh_hooks(root,host))
                self.assertEqual(json.loads(path.read_bytes()),activity.config(root,host))
                backups=list(path.parent.glob('*.bak'))
                self.assertEqual(len(backups),1)
                self.assertEqual(backups[0].read_bytes(),old)
                path.write_bytes(b'{"custom":true}')
                with self.assertRaises(ValueError):activity.refresh_hooks(root,host)
                self.assertEqual(path.read_bytes(),b'{"custom":true}')
    def test_upgrade_cursor(self):self.upgrade('cursor')
    def test_upgrade_claude(self):self.upgrade('claude')
    def test_receipts(self):
        with tempfile.TemporaryDirectory() as tmp,patch.dict(os.environ,CODELENS_DATA=tmp):
            root=Path(tmp)
            for host in ('Claude','Cursor'):
                activity.capture(root,host,dict(hook_event_name='SessionStart',session_id='test'),hook=True)
            activity.capture(root,'Claude',dict(hook_event_name='PostToolUse',session_id='test',tool_name='Write',file_path='sensitive.py'),native=True)
            with closing(sqlite3.connect(activity.database(root))) as db:
                rows=live.recent_agents(db)
                self.assertEqual([(r['host'],r['channel']) for r in rows],[('Claude','Stream'),('Cursor','Hook')])
                self.assertNotIn('sensitive',str(rows))
