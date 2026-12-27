import unittest, tempfile, os, sys, json, subprocess, sqlite3
from unittest.mock import patch
from pathlib import Path
from contextlib import closing
import activity as a, agent_mcp as m

class Pulse(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root=Path(tmp.name).resolve()
        env=patch.dict(os.environ,CODELENS_DATA=tmp.name)
        env.start()
        self.addCleanup(env.stop)
    def emit(self,kind,uid,**opts):
        return m.record(self.root,dict(host='codex',session='private-id',kind=kind,id=uid,**opts))
    def rows(self):
        with closing(sqlite3.connect(a.database(self.root))) as db:
            return db.execute('select turn,choice,reason from telemetry order by ident').fetchall()
    def test_turn(self):
        self.emit('prompt','p')
        self.emit('edit','e',path='abc.py')
        a.capture(self.root,'Claude',dict(session_id='private-id',hook_event_name='PostToolUse'))
        a.capture(self.root,'Codex',dict(session_id='private-id',hook_event_name='Stop'))
        self.emit('edit','e2',path='abc.py')
        self.assertEqual([r[0] for r in self.rows()],[None,1,None,1,None])
    def test_receipt(self):
        for i in range(2):self.emit('usage','u',model='GPT',input=123,output=42)
        self.assertEqual(m.brief(self.root)['usage']['total'],165)
    def test_demo_excluded(self):
        a.sample(self.root)
        self.assertIsNone(m.brief(self.root)['usage']['total'])
    def test_validation(self):
        with self.assertRaises(ValueError):self.emit('usage','u',model='GPT',input=-1,output=42)
        with self.assertRaises(ValueError):self.emit('edit','e',path='../secret.py')
        with self.assertRaises(KeyError):self.emit('prompt','p',prompt='private')
    def test_decision(self):
        self.emit('decision','d',choice='SQLite',reason='Simplicity')
        self.assertEqual(self.rows()[0],(None,'SQLite','Simplicity'))
    def test_stdio(self):
        messages=[dict(method='initialize',params=dict(protocolVersion='2025-06-18')),dict(method='tools/list'),
          dict(method='tools/call',params=dict(name='record_event',arguments=dict(host='claude',session='private-id',id='01',kind='prompt'))),
          dict(method='tools/call',params=dict(name='project_brief'))]
        wire=''.join(json.dumps(dict(jsonrpc='2.0',id=i,**msg))+'\n' for i,msg in enumerate(messages))
        r=subprocess.run([sys.executable,'-I','agent_mcp.py',str(self.root)],input=wire,text=True,capture_output=True,check=True,timeout=10)
        self.assertNotIn('private-id',r.stdout)
        self.assertIn('UserPromptSubmit',r.stdout)
        self.assertEqual(len([json.loads(s)['result'] for s in r.stdout.splitlines()]),4)
    def test_pause(self):
        m.brief(self.root)
        with closing(sqlite3.connect(a.database(self.root))) as db,db:
            db.execute("insert into preferences values('pause',1)")
        self.assertEqual(self.emit('prompt','p'),'paused')
        self.assertFalse(self.rows())
