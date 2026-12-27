from pathlib import Path
from contextlib import closing
import unittest,tempfile,json,sqlite3,os
from unittest.mock import patch
import native15 as n,activity as a,grounded15 as g

class Native(unittest.TestCase):
    def setUp(self):
        temp=tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root=Path(temp.name).resolve()
        env=patch.dict(os.environ,CODELENS_DATA=str(self.root/'events'))
        env.start()
        self.addCleanup(env.stop)
    def play(self,events,host='codex'):
        return n.consume(self.root,[b'not-json']+[json.dumps(x) for x in events],host)
    def rows(self):
        with closing(sqlite3.connect(a.database(self.root))) as db:
            return db.execute('select stage,path,turn,inp,out from activity join telemetry on activity.id=telemetry.ident join native_receipts n on n.ident=activity.id order by activity.id').fetchall()
    def test_native(self):
        events=[dict(type='thread.started',thread_id='private'),dict(type='turn.started'),
            dict(type='item.completed',item=dict(type='file_change',status='completed',id='k',changes=[dict(path='x.py'),dict(path='../x.py'),dict(path='y.ts')])),
            dict(type='turn.completed',usage=dict(input_tokens=25,cached_input_tokens=5,output_tokens=8,reasoning_output_tokens=3))]
        self.assertEqual(self.play(events).edits,['x.py','y.ts'])
        self.assertEqual(self.play(events).edits,[])
        self.assertEqual(len(self.rows()),5)
        self.assertEqual(self.rows()[2][2],2)
        self.assertEqual(self.rows()[-1][3:],(25,8))
    def test_failed(self):
        events=[dict(type='thread.started',thread_id='s'),dict(type='turn.started'),dict(type='item.completed',item=dict(type='file_change',status='failed',id='a',changes=[dict(path='z.py')]))]
        self.assertFalse(self.play(events).edits)
        self.assertEqual(self.rows()[-1][0],'PostToolUseFailure')
    def test_claude(self):
        events=[dict(type='system',subtype='init',session_id='private'),
                dict(type='assistant',message=dict(content=[dict(type='tool_use',id='a',name='Write',input=dict(file_path='x.py',content='DO_NOT_STORE'))])),
                dict(type='user',message=dict(content=[dict(type='tool_result',tool_use_id='a')]))]
        self.assertEqual(self.play(events,'claude').edits,['x.py'])
        self.assertNotIn(b'DO_NOT_STORE',a.database(self.root).read_bytes())
    def test_cursor(self):
        events=[dict(type='system',subtype='init',session_id='private'),
                dict(type='tool_call',subtype='completed',call_id='id',tool_call=dict(writeToolCall=dict(args=dict(path='x.ts'),result=dict(success={})))) ]
        self.assertEqual(self.play(events,'cursor').edits,['x.ts'])
    def test_exact_import(self):
        known=[dict(kind='Import',text='Imports express'),dict(kind='Import',text='Imports redis')]
        self.assertEqual(g.candidates('Which source imports Redis?',known),known[1:])
    def test_absent(self):
        self.assertFalse(g.candidates('Which route handles /balances?',[dict(kind='Route',text='GET /balances2')]))
    def test_exact_identifier(self):
        self.assertFalse(g.candidates('Where is send_message defined?',[dict(kind='Symbol',text='Declares send_messages')]))
