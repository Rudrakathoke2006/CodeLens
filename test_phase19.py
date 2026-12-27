import unittest,json,tempfile,sys,ast,os
from pathlib import Path
from unittest.mock import patch
import connect16 as agent,describe19,rag,native15
class Phase19(unittest.TestCase):
    def test_fresh_results(self):
        old,new=[json.loads(Path(f).read_text()) for f in ('baseline19.json','results19.json')]
        self.assertEqual(old['sources'],new['sources'])
        for group,a,b in [('fresh',1,9),('replay',3,21)]:
            key=lambda r:(r['path'],r['name'],r['line'],r.get('q'))
            self.assertEqual(list(map(key,old[group])),list(map(key,new[group])))
            self.assertEqual(sum(r['hit'] for r in old[group]),a)
            self.assertEqual(sum(r['hit'] for r in new[group]),b)
    def test_documentation(self):
        symbols=[dict(name='handle',line=1)]
        describe19.index(ast.parse('def handle():\n    """Rotate telemetry archives nightly."""'),symbols)
        self.assertNotIn('telemetry',str(symbols))
        facts=rag.facts(dict(files=[dict(path='x.py',symbols=symbols)]))
        self.assertEqual(describe19.lookup('Which function rotates telemetry archives?',facts)[0]['line'],1)
        self.assertFalse(describe19.lookup('Why are telemetry archives rotated?',facts))
    def test_timeout(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(agent.invoke('cursor',[sys.executable,'-c','import time;time.sleep(10)'],Path(d),'One task',timeout=.1),(124,[]))
    def test_provider_errors(self):
        for host in ('claude','cursor'):
            with tempfile.TemporaryDirectory() as d,patch.dict(os.environ,CODELENS_DATA=d):
                code,edits=agent.invoke(host,[sys.executable,'-c',"import json;print(json.dumps(dict(type='result',is_error=True)))"],Path(d),'One task')
                self.assertEqual((code,edits),(1,[]))
    def test_unverified(self):
        with patch('subprocess.run') as run:
            run.return_value.stdout=b'Unauthenticated'
            run.return_value.stderr=b''
            run.return_value.returncode=0
            self.assertEqual(agent.status('cursor',['agent']),'signed out')
    def test_false_success(self):
        with tempfile.TemporaryDirectory() as d,patch.dict(os.environ,CODELENS_DATA=d):
            events=[dict(type='system',subtype='init',session_id='demo'),dict(type='tool_call',subtype='completed',call_id='1',tool_call=dict(writeToolCall=dict(args=dict(path='foo.py'),result=dict(success=False))))]
            self.assertEqual(native15.consume(d,map(json.dumps,events),'cursor').edits,[])
