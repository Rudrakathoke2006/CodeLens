import unittest, tempfile, json, sys
from pathlib import Path
import scope24,connect16,native15
from unittest.mock import patch

class Phase25(unittest.TestCase):
    def test_windows(self):
        rows=[dict(path=k+'/log.py') for k in ('a','my folder')]
        for q,n in [(r'In a\log.py, print',0),(r'In "my folder\log.py", print',1)]:
            self.assertEqual(scope24.scope(q,rows),('print',[rows[n]],None))
        for q in ('In log.py, print','In ../log.py, print','In lost/log.py, print'):
            self.assertEqual(scope24.scope(q,rows)[1],[])
    def test_targets(self):
        rows=[dict(path=k+'.py',text='Declares to_str',kind='Symbol') for k in ('users','books')]
        self.assertEqual(scope24.representation('Convert a book into a string',rows)[0]['path'],'books.py')
        self.assertFalse(scope24.representation('Do not convert a book into a string',rows))
        self.assertFalse(scope24.representation('Convert a book into a string',rows*2))
    def test_probe_interrupted_after_write(self):
        with tempfile.TemporaryDirectory() as t:
            f=Path(t)/'fixture.py'
            for host in ('claude','cursor'):
                events=[dict(type='system',subtype='init',session_id='example')]
                if host=='cursor':
                    events.append(dict(type='tool_call',subtype='completed',call_id='a',tool_call=dict(writeToolCall=dict(args=dict(path='TEMP_FILE'),result=dict(success={})))))
                else:
                    events.extend([dict(type='assistant',message=dict(content=[dict(type='tool_use',id='a',name='Write',input=dict(file_path='TEMP_FILE'))])),dict(type='user',message=dict(content=[dict(type='tool_result',tool_use_id='a')]))])
                f.write_text('import sys\nname=sys.argv[2].split()[2]\nopen(name,"w").write("sample = 16")\nfor line in '+repr([json.dumps(x) for x in events])+':print(line.replace("TEMP_FILE",name))')
                probe=connect16.probe(host,[sys.executable,str(f)])
                self.assertTrue(probe['file'] and probe['receipt'])
                self.assertEqual(probe['exit'],125)
                self.assertFalse(probe['passed'])
    def test_session_boundary(self):
        with patch.object(native15.ClientTrace,'save'):
            for host in ('Claude','Cursor'):
                trace=native15.ClientTrace('.',host)
                trace.feed(dict(type='system',subtype='init',session_id='a'))
                trace.feed(dict(type='result',subtype='success',session_id='b'))
                self.assertFalse(trace.completed)
                trace.pending['unfinished']=1
                trace.feed(dict(type='result',subtype='success',session_id='a'))
                self.assertFalse(trace.completed)
    def test_pairs(self):
        for a,b,n in [('baseline','results',16),('transfer-old','transfer-new',16),('unseen-old','unseen-new',12)]:
            for k in ('local','minilm'):
                x,y=[json.loads(Path(__file__).with_name(p+'25.json').read_text())[k] for p in (a,b)]
                self.assertEqual(x['sources'],y['sources'])
                self.assertEqual(len(x['rows']),n)
                for old,new in zip(x['rows'],y['rows'],strict=True):
                    for key in ('name','path','line','q'):self.assertEqual(old[key],new[key])
