import json, unittest, sqlite3, tempfile, http.client
from unittest.mock import patch
from pathlib import Path
from contextlib import closing
import rag
from live import record,HERE

class RAGTests(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.filename=Path(tmp.name)/'db'
        with closing(sqlite3.connect(self.filename)) as db:
            record(db,HERE/'demo')
        self.engine=rag.Assistant(self.filename)
        self.opts=dict(q='Where is PostgreSQL used?',scan=1)

    def run_query(self,**args):
        return self.engine.run({**self.opts,**args})

    def test_search_and_persistence(self):
        answer=self.run_query()
        self.assertIn('psycopg',answer['answer'])
        self.assertEqual(answer['refs'][0]['line'],3)
        with closing(sqlite3.connect(self.filename)) as db:
            self.assertGreater(db.execute('select count(*) from vectors').fetchone()[0],0)

    def test_cosine(self):
        a=rag.unit({'x':1,'y':2})
        self.assertAlmostEqual(rag.cosine(a,a),1)
        self.assertEqual(rag.cosine(a,{'z':1}),0)
        self.assertEqual(rag.unit({}),{})

    def test_context_budget(self):
        out=self.run_query(q='payment transfer SQL table',limit=300)
        self.assertLessEqual(out['characters'],300)
        self.assertTrue(out['refs'])

    def test_cache_and_scope(self):
        self.run_query()
        self.assertTrue(self.run_query(q='Where is Postgres used?')['cached'])
        self.assertFalse(self.run_query(q='Where is Postgres not used?')['cached'])
        self.assertFalse(self.run_query(limit=600)['cached'])
        with closing(sqlite3.connect(self.filename)) as db,db:
            row=json.loads(db.execute('SELECT data FROM scans').fetchone()[0])
            row['files'][0]['revision']='different'
            db.execute('INSERT INTO scans(data) VALUES(?)',(json.dumps(row),))
        self.assertFalse(self.run_query(scan=2)['cached'])

    def test_hardware(self):
        items=[dict(name='tiny',size=2**29),dict(name='big',size=8*2**30)]
        self.assertEqual(rag.choose(items,3),'tiny')
        self.assertEqual(rag.choose(items,None),'extract')

    def test_unknown(self):
        res=self.run_query(q='unrelatedxyz')
        self.assertEqual(res['refs'],[])
        self.assertEqual(res['calls'],0)

    def test_validation(self):
        refs=[{'ref':'E1'}]
        self.assertFalse(rag.grade('Claim [E99]',refs)['passed'])
        self.assertFalse(rag.grade('A [E1]\nB',refs)['passed'])
        self.assertTrue(rag.grade('A [E1]',refs)['passed'])

    def test_ollama_contract(self):
        def fake(path,payload=None):
            if path=='/api/tags':return {'models':[{'name':'tiny','size':42}]}
            self.assertEqual(path,'/api/chat')
            self.assertIn('[E1]',payload['messages'][1]['content'])
            self.assertFalse(payload['stream'])
            return dict(message={'content':'PostgreSQL driver [E1]'},prompt_eval_count=20,eval_count=5,eval_duration=1000000000)
        with patch.object(rag,'request',side_effect=fake):
            a=self.run_query(model='tiny')
            self.assertEqual(a['reported'],25)
            self.assertEqual(a['speed'],5)
            b=self.run_query(model='tiny')
            self.assertEqual(b['output'],0)
            self.assertEqual(b['calls'],1)

    def test_bad_citations_fall_back(self):
        with patch.object(rag,'models',return_value=[dict(name='tiny')]),patch.object(rag,'generate',return_value=('unsupported [E91]',20,3,None)):
            x=self.run_query(model='tiny')
            self.assertEqual(x['provider'],'Extractive')
            self.assertNotIn('unsupported',x['answer'])
            self.assertEqual(x['reported'],23)
            self.assertTrue(x['rejected'])

    def test_no_cloud_without_confirmation(self):
        with patch.dict(rag.os.environ,CODELENS_OPENAI_KEY='dummy'),patch.object(rag,'request') as network:
            preview=self.run_query(model='cloud',action='preview')
            with self.assertRaises(ValueError): self.run_query(model='cloud')
            with self.assertRaises(ValueError): self.run_query(model='cloud',approval=preview['approval'],q='Which payment route?')
            with self.assertRaises(ValueError): self.run_query(model='cloud',action='benchmark')
            network.assert_not_called()
            network.return_value=dict(output=[dict(content=[dict(type='output_text',text='Driver [E1]')])],usage=dict(input_tokens=8,output_tokens=4))
            a=self.run_query(model='cloud',approval=preview['approval'])
            self.assertEqual(a['reported'],12)
            self.assertFalse(network.call_args.args[1]['store'])

    def test_ollama_embedding(self):
        with patch.object(rag,'request',return_value={'embeddings':[[3,4]]}) as request:
            v=rag.embed(['abc'],'example-embed')
            self.assertEqual(v,[{'0':.6,'1':.8}])
            self.assertEqual(request.call_args.args[0],'/api/embed')

    def test_missing_models(self):
        with patch.object(rag,'models',return_value=[]),patch.object(rag,'encoder',side_effect=RuntimeError):
            a=self.run_query(mode='minilm',model='unknown')
            self.assertEqual(len(a['alerts']),2)
            self.assertEqual(a['mode'],'local')
            self.assertEqual(a['provider'],'Extractive')

    def test_local_benchmark(self):
        self.run_query()
        res=self.run_query(action='benchmark')
        self.assertEqual(len(res['runs']),3)
        self.assertFalse(any(x['cached'] for x in res['runs']))

    def test_empty_or_oversized(self):
        for q in [' ','a'*501]:
            with self.assertRaises(ValueError):self.run_query(q=q)


    def test_unknown_path(self):
        refs=[dict(ref='E1',text='GET /accounts')]
        self.assertFalse(rag.grade('GET /invented [E1]',refs)['passed'])
        self.assertTrue(rag.grade('GET /accounts [E1]',refs)['passed'])

    def test_equivalent_question(self):
        self.run_query()
        self.assertTrue(self.run_query(q='Where can I find Postgres?')['cached'])

    def test_origin(self):
        import os
        from live import launch
        with patch.dict(os.environ,CODELENS_DATA=str(self.filename.parent)):
            server,db=launch(HERE/'demo',0)
            try:
                conn=http.client.HTTPConnection('127.0.0.1',server.server_port,timeout=4)
                conn.request('POST','/ask','{}',{'Origin':'https://example.invalid','Content-Type':'application/json'})
                self.assertEqual(conn.getresponse().status,403)
                conn.close()
            finally:
                server.shutdown()
                server.server_close()
                db.close()
