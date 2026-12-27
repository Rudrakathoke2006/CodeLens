"""Exercise Phase 8 against a real local backend, temporary demo and browser."""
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

        nav('Performance')
        p.locator('#run9').click()
        p.get_by_text('Measured locally',exact=False).wait_for(timeout=30000)
        assert '100 successful · 0 errors' in p.locator('#range9').inner_text()
        assert 'by_account' in p.locator('#sql9').inner_text()
        p.locator('#base9').fill('1000000')
        assert 'Above budget' in p.locator('#scale9').inner_text()
        p.locator('#base9').fill('5')
        with p.expect_download() as download:
            p.locator('#save9').click()
        import json
        assert json.loads(download.value.path().read_text())['count']==100
        assert 'codelens_p95_milliseconds' in p.request.get(p.url+'metrics').text()
        p.screenshot(path='performance-preview.png')
        assert not errors,errors
        print('Performance checks passed')
    finally:
        server.shutdown()
        server.server_close()
        writer.close()
