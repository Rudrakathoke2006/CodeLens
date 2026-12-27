"""Feed representative host payloads through real generated hook commands."""
import json, os, sqlite3, subprocess, sys, tempfile, unittest
from pathlib import Path
from unittest.mock import patch
from contextlib import closing
import activity as a

class AgentBridge(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory(prefix='CodeLens agent tests ')
        self.addCleanup(tmp.cleanup)
        self.root=Path(tmp.name).resolve()
        env=patch.dict(os.environ,CODELENS_DATA=str(self.root/'state'))
        env.start()
        self.addCleanup(env.stop)

    def send(self,host,key,event):
        cfg=a.config(self.root,host)
        record=cfg.get('hooks',cfg.get('codelens'))[key][0]
        cmd=record.get('command') or record['hooks'][0]['command']
        event.update(prompt='PRIVATE',lastUserInput='PRIVATE',tool_response='PRIVATE')
        result=subprocess.run(cmd,input=json.dumps(event).encode(),capture_output=True,check=True,shell=True,timeout=8)
        self.assertNotIn(b'PRIVATE',result.stdout+result.stderr)
        self.assertFalse(result.stderr)

    def rows(self):
        with closing(sqlite3.connect(a.database(self.root))) as db:
            rows=db.execute('select origin,stage,tool,path,session from activity order by id').fetchall()
        self.assertNotIn('PRIVATE',str(rows))
        return rows

    def test_codex(self):
        event=dict(session_id='PRIVATE',hook_event_name='PostToolUse',tool_name='apply_patch',
                   tool_input=dict(command='PRIVATE'),tool_use_id='p')
        for i in range(2): self.send('codex','PostToolUse',event)
        self.assertEqual(len(self.rows()),1)
        self.assertEqual(self.rows()[0][:4],('Codex','PostToolUse','Patch',''))

    def test_cursor(self):
        self.send('cursor','afterFileEdit',dict(conversation_id='PRIVATE',hook_event_name='afterFileEdit',
                  file_path=str(self.root/'gateway.ts'),edits=['PRIVATE']))
        self.send('cursor','postToolUseFailure',dict(hook_event_name='postToolUseFailure',tool_name='Shell'))
        self.assertEqual(self.rows()[0][:4],('Cursor','AfterFileEdit','Edit','gateway.ts'))
        self.assertEqual(self.rows()[1][1],'PostToolUseFailure')

    def test_antigravity(self):
        for stage in ['PreToolUse','PostToolUse']:
            self.send('antigravity',stage,dict(conversationId='PRIVATE',hookEventName=stage,
                toolCall=dict(id='1',name='view_file',args=dict(AbsolutePath=str(self.root/'a.py')))))
        self.assertEqual(len(self.rows()),2)
        self.assertEqual(self.rows()[1][:4],('Antigravity','PostToolUse','Read','a.py'))

    def test_claude(self):
        self.send('claude','PreToolUse',dict(hook_event_name='PreToolUse',tool_name='Edit',
                  session_id='PRIVATE',tool_input=dict(file_path='a.py',content='PRIVATE')))
        self.assertEqual(self.rows()[0][:4],('Claude','PreToolUse','Edit','a.py'))

    def test_session(self):
        self.send('antigravity','SessionStart',dict(conversationId='PRIVATE',hookEventName='SessionStart'))
        self.assertEqual(self.rows()[0][:3],('Antigravity','SessionStart',''))
        self.assertEqual(a.normalize(self.root,'Antigravity',dict(hookEventName='PreToolUse',
          toolCall=dict(name='edit_file',args={'Path':'file.ts'})))[2:4],('Edit','file.ts'))

    def test_pause(self):
        for action in ['--pause','--resume']:
            subprocess.run([sys.executable,'activity.py',str(self.root),action],check=True)
            self.send('codex','UserPromptSubmit',dict(hook_event_name='UserPromptSubmit'))
        self.assertEqual(len(self.rows()),1)

    def test_scope(self):
        for path in ['../outside.py','.hidden/key.py','.env','file.txt']:
            self.assertEqual(a.safe_path(self.root,path,None),'')
        with self.assertRaises(ValueError): a.normalize(self.root,'Cursor',dict(hook_event_name='bogus'))
