from unittest import TestCase
import tempfile,sqlite3,os
from unittest.mock import patch
from pathlib import Path
from contextlib import closing
import maintenance as m,activity as a,validate13 as v,accept_host

class Validation(TestCase):
    def setUp(self):
        temp=tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root=Path(temp.name).resolve()
        env=patch.dict(os.environ,CODELENS_DATA=temp.name)
        env.start()
        self.addCleanup(env.stop)
        self.file=a.database(self.root)
        self.db=sqlite3.connect(self.file)
        self.addCleanup(self.db.close)
        a.initialize(self.db)
    def test_future(self):
        self.db.execute('pragma user_version=14')
        with self.assertRaises(ValueError):a.initialize(self.db)
    def test_migration(self):
        self.db.execute('drop table hook_receipts')
        self.db.execute('pragma user_version=0')
        a.initialize(self.db)
        self.assertEqual(m.check(self.db),13)
    def test_write(self):
        self.assertEqual(v.workers(self.root,16)['stored'],16)
    def test_recovery(self):
        dest=self.root/'copy'
        self.assertEqual(m.copy_verified(self.file,dest),13)
        with self.assertRaises(FileExistsError):m.copy_verified(self.file,dest)
    def test_retention(self):
        a.sample(self.root)
        with self.db:
            self.db.execute("update activity set stamp='2000-01-01'")
            self.db.execute('create table scans(id integer primary key,stamp text)')
            self.db.execute("insert into scans values(1,'2000-01-01'),(2,'2000-01-01')")
        self.assertEqual(m.prune(self.db,2)['activity'],12)
        self.assertEqual(m.prune(self.db,2,True)['activity'],12)
        self.assertEqual(self.db.execute('select count(*) from telemetry').fetchone()[0],0)
        self.assertEqual(self.db.execute('select id from scans').fetchall(),[(2,)])
    def test_private(self):
        with patch.dict(os.environ,CODELENS_HIDE_PATHS='1'):a.sample(self.root)
        self.assertFalse(self.db.execute("select id from activity where path<>''").fetchall())
    def test_hook(self):
        a.sample(self.root)
        self.assertFalse(accept_host.observed(self.db,'Codex',0,'payments.py'))
        a.capture(self.root,'Codex',dict(hook_event_name='PostToolUse',file_path='x.py',tool_name='Edit'),hook=True)
        self.assertTrue(accept_host.observed(self.db,'Codex',0,'x.py'))
    def test_inference_contract(self):
        runs=v.generation(lambda *args:('account.py [E1]',40,10,1),'fixture')
        self.assertEqual(len(runs),3)
        self.assertFalse(runs[0]['flags'])
