import ast,os,tempfile,json,sqlite3,subprocess,sys,shlex,unittest
from pathlib import Path
from contextlib import closing
from unittest.mock import patch
import activity,semantic20,describe19,rag,live

class Phase20(unittest.TestCase):
    def test_results(self):
        ids=[]
        for mode,count in [('baseline',7),('local',8),('minilm',9)]:
            data=json.loads(Path(mode+'20.json').read_text())
            rows=data['rows']
            ids.append((data['sources'],[(r['name'],r['line'],r['q'],r['path']) for r in rows]))
            self.assertEqual(len(rows),18)
            self.assertEqual(sum(r['hit'] for r in rows),count)
            if mode=='minilm':self.assertTrue(all(r['provider']=='MiniLM description search' for r in rows))
        self.assertEqual(ids[0],ids[1])
        self.assertEqual(ids[1],ids[2])
    def test_cache_boundary(self):
        cache=semantic20.OrderedDict()
        for i in range(semantic20.LIMIT+1):semantic20.remember(cache,i,i)
        self.assertNotIn(0,cache)
        self.assertEqual(len(cache),semantic20.LIMIT)
    def test_stale_history(self):
        rows=[dict(docId='missing')]
        results,msg=semantic20.search('Which function?',rows,[],None)
        self.assertFalse(results)
        self.assertIn('memory',msg)
    def test_private_description(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            (root/'a.py').write_text('def archive():\n    """Rotate telemetry files nightly."""')
            dbpath=root/'store.sqlite'
            with closing(sqlite3.connect(dbpath)) as db:
                live.record(db,root)
                self.assertNotIn('telemetry',db.execute('select data from scans').fetchone()[0])
            with patch('rag.encoder',side_effect=OSError('unavailable')):
                output=rag.Assistant(dbpath).run(dict(q='Which function rotates telemetry?',mode='minilm',scan=1))
            self.assertTrue(output['alerts'])
            self.assertNotIn('docId',json.dumps(output))
            self.assertIn('archive',output['answer'])
    def hooks(self,host):
        with tempfile.TemporaryDirectory() as tmp,patch.dict(os.environ,CODELENS_DATA=tmp):
            root=Path(tmp).resolve()/'with spaces'
            root.mkdir()
            path=activity.install_hooks(root,host)
            original=path.read_bytes()
            with self.assertRaises(FileExistsError):activity.install_hooks(root,host)
            self.assertEqual(path.read_bytes(),original)
            hooks=json.loads(original)['hooks']
            (root/'sample.py').write_text('x=1')
            if host=='cursor':
                cmd=hooks['afterFileEdit'][0]['command']
                event=dict(hook_event_name='afterFileEdit',conversation_id='test',file_path=str(root/'sample.py'))
            else:
                cmd=hooks['PostToolUse'][0]['hooks'][0]['command']
                event=dict(hook_event_name='PostToolUse',session_id='test',tool_name='Write',tool_use_id='u',tool_input=dict(file_path=str(root/'sample.py')))
            subprocess.run(shlex.split(cmd),input=json.dumps(event).encode(),cwd=root,check=True,capture_output=True,timeout=20)
            with closing(sqlite3.connect(activity.database(root))) as db:
                rows=db.execute('select origin,path from activity join hook_receipts on ident=id').fetchall()
            self.assertEqual(rows,[(activity.HOSTS[host],'sample.py')])
    def test_claude_hook(self):self.hooks('claude')
    def test_cursor_hook(self):self.hooks('cursor')
    def test_unsupported(self):
        with self.assertRaises(ValueError):activity.install_hooks(Path('.'),'unknown')
