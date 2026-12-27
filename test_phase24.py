import unittest,json,sys
from unittest.mock import patch
from pathlib import Path
import scope24,connect16

class Phase24(unittest.TestCase):
    rows=[dict(path=p,text='Declares encode') for p in ('a/mod.py','b/mod.py')]
    def test_scope(self):
        for term in ('mod.py','absent.py'):
            _,docs,warning=scope24.scope('In '+term+', encode data',self.rows)
            self.assertEqual(docs,[])
            self.assertTrue(warning)
        q,docs,warning=scope24.scope('In b/mod.py, encode data',self.rows)
        self.assertEqual(docs,self.rows[1:])
        self.assertEqual(scope24.action(q,docs)[0]['path'],'b/mod.py')
        self.assertFalse(scope24.action('encode without padding',docs))
    def test_order(self):
        rows=[dict(text='Declares '+s) for s in ('cm_to_mm','mm_to_cm')]
        self.assertEqual(scope24.conversions('Convert mm to cm',rows)[0]['text'],rows[1]['text'])
        self.assertFalse(scope24.conversions('Convert mm to kg',rows))
    def test_login_probe(self):
        for host in ('claude','cursor'):
            for code,state,expected in [(1,'ready',1),(0,'missing',2),(0,'ready',0)]:
                with patch.object(sys,'argv',['cli',host,'login-probe']),patch.object(connect16,'client',return_value=[host]),patch.object(connect16.subprocess,'call',return_value=code),patch.object(connect16,'status',return_value=state) as status,patch.object(connect16,'probe',return_value=dict(exit=0,file=True,receipt=True,passed=True)) as probe:
                    self.assertEqual(connect16.main(),expected)
                    self.assertEqual(status.called,code==0)
                    self.assertEqual(probe.called,expected==0)
    def test_comparable(self):
        for a,b,n in [('baseline','results',20),('transfer-old','transfer-new',12)]:
            before,after=[json.loads(Path(__file__).with_name(k+'24.json').read_text()) for k in (a,b)]
            for mode in ('local','minilm'):
                self.assertEqual(before[mode]['sources'],after[mode]['sources'])
                self.assertEqual(len(after[mode]['rows']),n)
                for old,new in zip(before[mode]['rows'],after[mode]['rows'],strict=True):
                    for k in ('q','line','path','name'):self.assertEqual(old[k],new[k])
