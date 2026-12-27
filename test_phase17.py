import unittest,tempfile,json,sqlite3
from pathlib import Path
import rank17,live,rag,connect16
from contextlib import closing

def symbol(name,path='app.py'):
    return dict(kind='Symbol',text='Declares '+name,line=1,path=path)

class Search(unittest.TestCase):
    def test_exact_case(self):
        docs=[symbol('router'),symbol('Router')]
        self.assertEqual(rank17.lookup('Where is Router declared?',docs)[0]['text'],'Declares Router')
    def test_behavior(self):
        self.assertEqual(rank17.lookup('Which function renders a template from a string?',[symbol('render_template_string')])[0]['line'],1)
    def test_avoid_usage(self):
        for q in ('Where is json used?','Where is /json?','Why this function?','Where is qqq?'):
            self.assertFalse(rank17.lookup(q,[symbol('json')]))
    def test_across_limit_and_ties(self):
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/'store'
            data=dict(files=[dict(path=n,symbols=[dict(name='other',line=i) for i in range(1600)]+[dict(name='computePrice',line=1700)]) for n in ('a.py','b.py')])
            with closing(sqlite3.connect(path)) as db:
                db.execute('create table scans(id integer,data text)')
                db.execute('insert into scans values(1,?)',(json.dumps(data),))
                db.commit()
            engine=rag.Assistant(path)
            result=engine.run(dict(scan=1,q='Where is computePrice declared?'))
            for name in ('a.py','b.py'):self.assertIn(name,result['answer'])
            self.assertTrue(result['alerts'])
            self.assertEqual(result['calls'],0)
    def test_signature(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            start=live.signature(root)
            f=root/'test.py'
            f.write_text('a=1')
            first=live.signature(root)
            self.assertNotEqual(first,start)
            f.write_text('a=123')
            self.assertNotEqual(first,live.signature(root))
            f.unlink()
            self.assertEqual(start,live.signature(root))
    def test_no_cli_flags(self):
        with self.assertRaises(ValueError):connect16.invoke('cursor',[],Path('.'),'--help')
