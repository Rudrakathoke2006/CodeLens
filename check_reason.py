"""Exercise Phase 11 against a real local backend, temporary demo and browser."""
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


        nav('Decision lab')
        d=p.locator('#dl')
        def hit(s):d.get_by_role('button',name=s,exact=True).click()
        expect(d).to_contain_text('PostgreSQL')
        p.screenshot(path='reason-preview.png')
        hit('Evidence graph')
        expect(d).to_contain_text('Relational schema')
        hit('What if')
        p.locator('#dAxis').select_option(index=1)
        hit('Architecture')
        hit('Language')
        hit('Framework')
        hit('Database')
        d.locator('input[type=checkbox]').nth(1).check()
        expect(d.locator('#dView .note')).to_contain_text('SQLite')
        hit('Interview')
        d.locator('textarea').fill('PostgreSQL meets all requirements. Read nonexistent.py')
        hit('Check reasoning')
        expect(d).to_contain_text('Unverified file')
        hit('Ask local model')
        expect(d.locator('pre')).not_to_contain_text('Checking local',timeout=95000)
        for s in ('Draft ADR ↓','Compare ↓'):
            with p.expect_download() as down:hit(s)
            report=down.value.path().read_text(encoding='utf8')
            assert 'SQLite' in report and ('## Consequences' if s.startswith('Draft') else '| Option') in report
        p.set_viewport_size(dict(width=390,height=850))
        assert d.evaluate('d=>d.scrollWidth<=d.clientWidth+1')
        assert not errors,errors
        print('Decision lab browser checks passed')
    finally:
        server.shutdown()
        server.server_close()
        writer.close()

