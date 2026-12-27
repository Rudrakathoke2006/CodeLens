import tempfile,json,unittest
from pathlib import Path
from unittest.mock import patch
import activity,rag,live

class Release14(unittest.TestCase):
    def test_unseen_fact(self):
        refs=[dict(ref='E1',snippet='[E1] account.py declares GET /balances')]
        self.assertFalse(rag.grade('account.py uses blockchain [E1]',refs)['passed'])
        self.assertFalse(rag.grade('account.py uses Kubernetes [E1]',refs)['passed'])
        self.assertTrue(rag.grade('GET /balances [E1]',refs)['passed'])
    def test_patch(self):
        root=Path.cwd()
        msg=dict(tool_name='apply_patch',hook_event_name='PostToolUse',tool_input='*** Begin Patch\n*** Add File: x.py\n+private')
        self.assertEqual(activity.normalize(root,'Codex',msg)[3],'x.py')
        msg['tool_input']+='\n*** Add File: y.py'
        self.assertFalse(activity.normalize(root,'Codex',msg)[3])
    def test_reuse(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/'new_cache_case.py'
            p.write_text('import local_module')
            live.scan(p.parent)
            with patch('live.inventory',wraps=live.inventory) as parse:
                live.scan(p.parent)
                self.assertEqual(parse.call_count,0)
                (p.parent/'local_module.py').write_text('x=1')
                files=json.loads(live.scan(p.parent))['files']
                self.assertEqual(next(f for f in files if f['path']==p.name)['imports'][0]['target'],'local_module.py')
                self.assertEqual(parse.call_count,1)
                p.write_text('import another_module')
                live.scan(p.parent)
                self.assertEqual(parse.call_count,2)

