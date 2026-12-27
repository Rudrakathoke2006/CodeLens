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


        nav('Study studio')
        d=p.locator('#viva')
        def pick(name):
            d.get_by_role('button',name=name,exact=True).click()
        d.locator('[data-go=pick0]').click()
        fact=d.locator('#vBody h3').inner_text()
        pick('Test this step')
        if d.locator('#vAnswer').count():
            d.locator('#vAnswer').fill(fact)
            pick('Check answer')
        else:
            pick(fact)
        expect(d.locator('#vStats')).to_contain_text('100%')
        pick('Quiz')
        d.locator('#vAnswer').fill('incorrect')
        pick('Check answer')
        expect(d.locator('#vStats')).to_contain_text('50%')
        pick('Compare')
        d.locator('[data-go=trade1]').click()
        pick('Next scenario')
        for name,steps in [('Viva',3),('Explain',1)]:
            pick(name)
            for i in range(steps):
                d.locator('textarea').fill('Test response')
                pick('Review answer')
                d.locator('input[type=checkbox]').first.check()
                pick('Save self-rating')
                pick('Finish' if i==steps-1 else 'Next round')
        pick('My path')
        p.screenshot(path='study-preview.png')
        with p.expect_download() as download:
            d.locator('#vExport').click()
        assert 'Test response' in download.value.path().read_text(encoding='utf8')
        p.reload()
        nav('Study studio')
        expect(d.locator('#vStats')).to_contain_text('50%')
        p.set_viewport_size(dict(width=390,height=840))
        assert d.evaluate('d=>d.scrollWidth<=d.clientWidth+1')
        assert not errors,errors
        print('Study browser checks passed')
    finally:
        server.shutdown()
        server.server_close()
        writer.close()
