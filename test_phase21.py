import json,os,sys,tempfile,shlex,subprocess,unittest
from pathlib import Path
from unittest.mock import patch
import activity,verify21,semantic20

class Checks21(unittest.TestCase):
    def test_acronym(self):
        self.assertEqual(semantic20.identifier('AsyncXMLReader'),'Async XML Reader')
    def test_kind(self):
        q='Which class handles errors?'
        score=lambda kind:semantic20.preference(q,dict(category=kind,text='Declares Example'))
        self.assertGreater(score('class'),score('function'))
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root=Path(tmp.name).resolve()/'demo project'
        self.root.mkdir()
        env=patch.dict(os.environ,CODELENS_DATA=tmp.name)
        env.start()
        self.addCleanup(env.stop)
    def check_hook(self,host):
        self.assertEqual(verify21.setup(self.root,host),'missing')
        path=activity.install_hooks(self.root,host)
        self.assertEqual(verify21.setup(self.root,host),'configured')
        marker,name=verify21.begin(self.root,host)
        target=self.root/name
        target.write_text('probe = 21')
        self.assertFalse(verify21.verify(self.root,host,marker,name)['passed'])
        hooks=json.loads(path.read_text())['hooks']
        if host=='cursor':
            command=hooks['afterFileEdit'][0]['command']
            event=dict(hook_event_name='afterFileEdit',conversation_id='case',file_path=str(target))
        else:
            command=hooks['PostToolUse'][0]['hooks'][0]['command']
            event=dict(hook_event_name='PostToolUse',session_id='case',tool_name='Write',tool_use_id='e',tool_input=dict(file_path=str(target)))
        subprocess.run(shlex.split(command),input=json.dumps(event).encode(),capture_output=True,check=True,timeout=20)
        self.assertTrue(verify21.verify(self.root,host,marker,name)['passed'])
        self.assertFalse(verify21.verify(self.root,'claude' if host=='cursor' else 'cursor',marker,name)['passed'])
        self.assertFalse(verify21.verify(self.root,host,marker+1,name)['passed'])
        target.write_text('unrelated')
        self.assertFalse(verify21.verify(self.root,host,marker,name)['passed'])
    def test_cursor(self):self.check_hook('cursor')
    def test_claude(self):self.check_hook('claude')
    def test_settings(self):
        f=activity.install_hooks(self.root,'cursor')
        f.write_text('{}')
        self.assertNotEqual(verify21.setup(self.root,'cursor'),'configured')
    def test_comparison(self):
        old,new=[json.loads(Path(f+'21.json').read_text()) for f in ('baseline','results')]
        for mode in old:
            self.assertEqual(old[mode]['sources'],new[mode]['sources'])
            key=lambda row:(row['q'],row['path'],row['name'],row['line'])
            self.assertEqual(list(map(key,old[mode]['rows'])),list(map(key,new[mode]['rows'])))
            self.assertEqual(len(new[mode]['rows']),20)
