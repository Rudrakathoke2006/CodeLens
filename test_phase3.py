import json,subprocess,tempfile,unittest
from architecture import cycles,schema,gitlog,python_detail
from live import scan,HERE,Path

class Architecture(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        row=json.loads(scan(HERE/'demo'))
        cls.files={f['path']:f for f in row['files']}
        cls.pay=cls.files['payments.py']

    def test_calls(self):
        self.assertIn(('create_payment','book_transfer'),[(x['owner'],x['target']) for x in self.pay['calls']])
        self.assertEqual(self.pay['reads'][0]['target'],'transfers')

    def test_class(self):
        self.assertEqual(self.pay['classes'][1]['bases'],['Payment'])

    def test_contract(self):
        r=self.pay['routes'][0]
        self.assertEqual((r['response'],r['request']),('Receipt',['payment · Payment']))

    def test_middleware(self):
        self.assertEqual(self.pay['routes'][0]['guards'],['verify_user'])
        self.assertEqual(self.pay['middleware'][0]['name'],'trace_request')

    def test_schema(self):
        t=schema('-- CREATE TABLE wrong(a int);\nCREATE TABLE bill (amount DECIMAL(12,2), id int, primary key(id));')
        self.assertEqual(len(t),1)
        self.assertEqual(t[0]['fields'][0]['type'],'DECIMAL(12,2)')
        self.assertEqual(t[0]['keys'],['id'])

    def test_er(self):
        tables=self.files['schema.sql']['tables']
        self.assertEqual([t['refs'][0]['table'] for t in tables[1:]],['customers','accounts'])

    def test_cycles(self):
        files=[dict(path=k,imports=[dict(target=v) for v in values]) for k,values in {'a':'b','b':'ac','c':'','d':'d'}.items()]
        self.assertEqual(sorted(cycles(files)),[['a','b'],['d']])

    def test_unused(self):
        result=python_detail('import decimal as d, os\nprint(os.name)',[])
        self.assertEqual(result['unused'],[dict(name='d',line=1)])

    def test_git(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            def git(*args):
                import os
                env={k:v for k,v in os.environ.items() if not k.startswith('GIT_')}
                proc=subprocess.run(['git','-C',tmp,*args],env=env,capture_output=True)
                self.assertEqual(proc.returncode,0,proc.stderr)
            git('init')
            (root/'a.py').write_text('print(1)\n')
            git('add','a.py')
            git('-c','user.name=Test','-c','user.email=test@example.invalid','-c','commit.gpgsign=false','commit','-m','fixture')
            import os
            from unittest.mock import patch
            with patch.dict(os.environ,{k:v for k,v in os.environ.items() if not k.startswith('GIT_')},clear=True):
                self.assertEqual(gitlog(root)[0]['changes'][0],dict(path='a.py',plus='1',minus='0'))
