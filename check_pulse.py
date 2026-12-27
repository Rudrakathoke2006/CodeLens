"""Exercise Phase 12 against a real local backend, temporary demo and browser."""
import os, sys, tempfile, shutil
from pathlib import Path
sys.path.append('.browser')
from playwright.sync_api import sync_playwright,expect
from live import launch,record
with tempfile.TemporaryDirectory() as tmp, sync_playwright() as pw:
    os.environ['CODELENS_DATA']=tmp
    root=Path(tmp)/'demo'
    shutil.copytree('demo',root)
    server,writer=launch(root,0)
    try:
        try: browser=pw.chromium.launch(channel='msedge',args=['--enable-unsafe-swiftshader'])
        except Exception: browser=pw.chromium.launch(channel='chrome',args=['--enable-unsafe-swiftshader'])
        p=browser.new_page(viewport=dict(width=1440,height=980))
        p.set_default_timeout(8000)
        errors=[]
        p.on('pageerror',lambda e:(errors.append(str(e)),print(str(e)[:200])))
        p.goto('http://127.0.0.1:'+str(server.server_port))
        def click(name):
            p.locator('#studio').get_by_role('button',name=name,exact=True).first.click()
        def nav(name):p.locator('.s-rail').get_by_text(name,exact=True).click()
        p.locator('.s-node').first.wait_for()


        import activity,agent_mcp
        nav('Agent pulse')
        d=p.locator('#pulse12')
        def hit(s):d.get_by_role('button',name=s,exact=True).click()
        activity.sample(root.resolve())
        expect(d).to_contain_text('Demo · Cursor')
        expect(d).to_contain_text('Prompt #')
        hit('Collaboration')
        expect(p.locator('#pMain')).to_contain_text('↔')
        hit('Decisions')
        expect(d).to_contain_text('Transactions')
        hit('Token usage')
        expect(d).to_contain_text('No usage receipts')
        agent_mcp.record(root.resolve(),dict(host='codex',session='abc',id='u',kind='usage',model='GPT',input=120,output=48))
        expect(d).to_contain_text('120 in · 48 out')
        hit('Timeline')
        p.screenshot(path='pulse-preview.png')
        hit('Context brief')
        from unittest.mock import patch
        with patch('rag.models',return_value=[]):
            hit('Summarize locally')
            expect(p.locator('#pResult')).to_contain_text('unavailable')
        with patch('rag.choose',return_value='local'),patch('rag.models',return_value=[]),patch('rag.generate',return_value=('fixture summary',0,0,0)):
            hit('Summarize locally')
            expect(p.locator('#pResult')).to_contain_text('fixture summary')
        with p.expect_download() as down:hit('Export brief ↓')
        assert 'grouped lines' in down.value.path().read_text(encoding='utf8')
        p.set_viewport_size(dict(width=390,height=850))
        assert d.evaluate('d=>d.scrollWidth<=d.clientWidth+1')
        assert not errors,errors
        print('Pulse checks passed')
    finally:
        server.shutdown()
        server.server_close()
        writer.close()

