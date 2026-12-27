import unittest,tempfile,os,json,hashlib
from pathlib import Path
from unittest.mock import patch
import connect16,native15,holdout18

class Release18(unittest.TestCase):
    def test_cursor_install(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/'index.js'
            p.touch()
            self.assertFalse(connect16.configured_client('cursor',p))
            p.with_name('node.exe').touch()
            self.assertEqual(connect16.configured_client('cursor',p)[1],str(p))
            self.assertFalse(connect16.configured_client('cursor','index.js'))
    def test_hidden_target(self):
        self.assertEqual(holdout18.cases('def alpha():\n    """Call alpha to create a new variable."""'),[])
    def cursor(self,completion):
        with tempfile.TemporaryDirectory() as tmp,patch.dict(os.environ,CODELENS_DATA=tmp):
            init=dict(type='system',subtype='init',session_id='example')
            def event(stage,call):
                return dict(type='tool_call',call_id='id',subtype=stage,tool_call=dict(writeToolCall=call))
            start=event('started',dict(args=dict(path='a.py')))
            end=event('completed',completion)
            return native15.consume(tmp,map(json.dumps,[init,start,end]),'cursor').edits
    def test_missing_path(self):
        self.assertEqual(self.cursor(dict(result=dict(success={}))),['a.py'])
    def test_conflicting_path(self):
        self.assertFalse(self.cursor(dict(result=dict(success={}),args=dict(path='b.py'))))
    def test_failed_call(self):
        self.assertFalse(self.cursor(dict(result=dict(error='blocked'))))
    def test_evidence(self):
        r=json.loads(Path('holdout18.json').read_text())
        for f,value in r['code'].items():
            self.assertEqual(holdout18.digest(Path('rag18.snapshot' if f=='rag.py' else f).read_bytes()),value)
        self.assertEqual(set(r['sources']),set(holdout18.MODULES))
        self.assertTrue(r['rows'])
        for row in r['rows']:
            for k in ('default','neural'):
                if row[k]['hit']:self.assertEqual(row[k]['line'],row['line'])

    def test_reviewer(self):
        import review18
        q='Which symbol?'
        k=review18.digest(q.encode())
        data={'rows':[dict(kind='description',name='foo',module='m',line=5,questionHash=k)]}
        row=[k,'m',q,'foo','5']
        self.assertEqual(review18.score(data,[row]),(1,1))
        for rows in ([],[row,row],[row[:-1]+['']]):
            with self.assertRaises(ValueError):review18.score(data,rows)
