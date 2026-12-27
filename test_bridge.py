import json, tempfile, os, sys, time, subprocess, unittest, http.client
from pathlib import Path

class Bridge(unittest.TestCase):
    def test_bridge(self):
        with tempfile.TemporaryDirectory() as tmp:
            env=dict(os.environ,CODELENS_DATA=tmp)
            file=Path(tmp)/'sample.py'
            file.write_text('import redis')
            proc=subprocess.Popen([sys.executable,'live.py',tmp,'--extension'],
                    stdin=subprocess.PIPE,stdout=subprocess.PIPE,env=env)
            try:
                url=proc.stdout.readline().decode().strip()
                print('Self-checked',url)
                def get():
                    c=http.client.HTTPConnection('localhost',int(url.rstrip('/').split(':')[-1]),timeout=4)
                    c.request('GET','/history')
                    return json.loads(c.getresponse().read())
                self.assertIn('redis',get()['rows'][-1]['files'][0]['facts'])
                proc.stdin.write((json.dumps(dict(path=str(file)))+'\n').encode())
                proc.stdin.flush()
                event=dict(hook_event_name='PostToolUse',tool_name='Edit',tool_use_id='e1',
                           tool_input=dict(file_path=str(file),content='PRIVATE'))
                for _ in range(2):
                    subprocess.run([sys.executable,'activity.py',tmp],env=env,check=True,
                                   input=json.dumps(event).encode())
                file.write_text('import jwt')
                for _ in range(15):
                    result=get()
                    if len(result['rows'])==2 and len(result['events'])==2: break
                    time.sleep(.2)
                self.assertEqual(len(result['events']),2)
                self.assertEqual({e['origin'] for e in result['events']},{'Claude','VS Code'})
                self.assertNotIn('PRIVATE',json.dumps(result))
                self.assertIn('jwt',result['rows'][-1]['files'][0]['facts'])
            finally:
                proc.kill()
                proc.communicate()
