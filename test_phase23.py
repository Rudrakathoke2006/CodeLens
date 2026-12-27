import unittest,json,tempfile,http.client,os
from pathlib import Path
from unittest.mock import patch
from contextlib import closing
import activity,live,semantic20

class Release23(unittest.TestCase):
    def test_protocol(self):
        for left,right,n in [('baseline','results',20),('transfer-old','transfer-new',17)]:
            old,new=[json.loads(Path(k+'23.json').read_text()) for k in (left,right)]
            for arm in ['local','minilm']:
                self.assertEqual(old[arm]['sources'],new[arm]['sources'])
                self.assertEqual(len(new[arm]['rows']),n)
                for a,b in zip(old[arm]['rows'],new[arm]['rows'],strict=True):
                    for key in ('path','name','line','q'):self.assertEqual(a[key],b[key])
                    if b['hit']:self.assertEqual(b['returned'],[b['path'],b['line']])
    def test_live_state(self):
        with tempfile.TemporaryDirectory() as tmp,patch.dict(os.environ,CODELENS_DATA=tmp):
            root=Path(tmp).resolve()/'sample'
            root.mkdir()
            server,db=live.launch(root,0)
            def summary():
                with closing(http.client.HTTPConnection('127.0.0.1',server.server_port,timeout=10)) as c:
                    c.request('GET','/summary')
                    return json.loads(c.getresponse().read())
            try:
                before=summary()
                self.assertEqual(before['hookState']['Claude'],'missing')
                settings=activity.install_hooks(root,'claude')
                activity.capture(root,'Claude',dict(hook_event_name='SessionStart',session_id='demo'),hook=True)
                active=summary()
                self.assertEqual(active['id'],before['id'])
                self.assertEqual(active['hookState']['Claude'],'configured')
                self.assertEqual(active['agents'][0]['host'],'Claude')
                settings.write_text('invalid')
                after=summary()
                self.assertEqual(after['hookState']['Claude'],'check configuration')
                self.assertEqual(after['agents'],active['agents'])
            finally:
                server.shutdown()
                server.server_close()
                db.close()
    def test_private_penalty(self):
        target=dict(text='Declares _impl',category='function')
        self.assertLess(semantic20.preference('Find the function',target),semantic20.preference('Find the private function',target))
