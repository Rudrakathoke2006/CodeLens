import unittest,json,sys,tempfile,hashlib
from pathlib import Path
from unittest.mock import patch
from types import SimpleNamespace
import connect16 as c,external16 as ex

class Release16(unittest.TestCase):
    def test_snapshot(self):
        result=json.loads(Path('external-results.json').read_text(encoding='utf8'))
        for path,digest in result['hashes'].items():
            self.assertEqual(hashlib.sha256(Path({'rag.py':'rag16.snapshot','live.py':'live16.snapshot','engine.py':'engine16.snapshot'}.get(path,path)).read_bytes().replace(b'\r\n',b'\n')).hexdigest(),digest)
        self.assertEqual(len(result['rows']),18)
        for key,count in [('correct',11),('retrieved',15),('keyword',8)]:
            self.assertEqual(sum(row[key] for row in result['rows']),count)
    def test_wrong_line(self):
        target=dict(file='app.py',name='start',lines=[2])
        doc=dict(path='app.py',line=3,kind='Symbol',text='Declares start')
        self.assertFalse(ex.matches(doc,target))
        self.assertTrue(ex.matches(dict(doc,line=2),target))
    def test_login_detection(self):
        for host,status in [('claude',b'{"loggedIn":false}'),('cursor',b'Not authenticated')]:
            with patch('subprocess.run',return_value=SimpleNamespace(stdout=status,stderr=b'',returncode=1)):
                self.assertEqual(c.status(host,['client']),'signed out')
    def test_missing(self):
        self.assertEqual(c.status('claude',[]),'missing')
    def playback(self,host,events):
        with tempfile.TemporaryDirectory() as t:
            path=Path(t)/'fixture.py'
            path.write_text('import sys,json\nname=sys.argv[2].split()[2]\nopen(name,"w").write("sample = 16")\nfor line in '+repr([json.dumps(x) for x in events])+':print(line.replace("TEMP_FILE",name))',encoding='utf8')
            return c.probe(host,[sys.executable,str(path)])
    def test_file_alone_is_not_evidence(self):
        self.assertFalse(self.playback('cursor',[])['passed'])
    def test_cursor_subprocess_fixture(self):
        self.assertTrue(self.playback('cursor',[dict(type='system',subtype='init',session_id='example'),
            dict(type='tool_call',subtype='completed',call_id='a',tool_call=dict(writeToolCall=dict(args=dict(path='TEMP_FILE'),result=dict(success={})))),dict(type='result',subtype='success')])['passed'])
    def test_claude_subprocess_fixture(self):
        self.assertTrue(self.playback('claude',[dict(type='system',subtype='init',session_id='example'),
            dict(type='assistant',message=dict(content=[dict(type='tool_use',id='a',name='Write',input=dict(file_path='TEMP_FILE'))])),
            dict(type='user',message=dict(content=[dict(type='tool_result',tool_use_id='a')])),dict(type='result',subtype='success')])['passed'])
