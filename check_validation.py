"""Exercise Phase 13 against a real local backend, temporary demo and browser."""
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


        nav('Validation lab')
        d=p.locator('#proof')
        def hit(s):d.get_by_role('button',name=s,exact=True).click()
        expect(d).to_contain_text('Scan duration')
        p.screenshot(path='validation-preview.png')
        hit('Recommendations')
        expect(d).to_contain_text('SQLite')
        hit('Claim checks')
        expect(d).to_contain_text('Citation and evidence checks')
        hit('Learning study')
        d.locator('textarea').fill('name,99')
        hit('Calculate change')
        expect(d).to_contain_text('Use two numbers')
        d.locator('textarea').fill('40,60\n80,90')
        hit('Calculate change')
        expect(d).to_contain_text('15.00 percentage points')
        with p.expect_download() as down:hit('Download data ↓')
        import json
        result=json.loads(down.value.path().read_text())
        assert result['pairedAssessment']['meanChange']==15
        hit('Local AI')
        expect(d).to_contain_text('10 / 10 labeled questions')
        d.locator('details').first.click()
        expect(d).to_contain_text('psycopg')
        hit('External validation')
        expect(d).to_contain_text('11 / 18')
        expect(d).to_contain_text('Descriptive prompts · 2 / 9')
        d.locator('details').first.click()
        expect(d).to_contain_text('Expected app.py')
        p.screenshot(path='external-preview.png')
        hit('Repository scale')
        expect(d).to_contain_text('2,415')
        d.locator('details').first.click()
        expect(d).to_contain_text('Expected shortcuts.py')
        p.screenshot(path='scale-preview.png')
        hit('Held-out checks')
        expect(d).to_contain_text('Docstring descriptions')
        d.locator('details').first.click()
        expect(d).to_contain_text('Expected line 141')
        p.screenshot(path='heldout-preview.png')
        hit('Description search')
        expect(d).to_contain_text('9 / 18')
        expect(d).to_contain_text('21 / 24')
        d.locator('details').first.click()
        expect(d).to_contain_text('Expected base64.py')
        p.screenshot(path='description-preview.png')
        hit('Unfamiliar questions')
        expect(d).to_contain_text('First citation accuracy')
        expect(d).to_contain_text('MiniLM · 9 / 18')
        d.locator('details').first.click()
        expect(d).to_contain_text('Expected glob.py')
        p.screenshot(path='unfamiliar-preview.png')
        hit('Search comparison')
        expect(d).to_contain_text('16 / 20')
        expect(d).to_contain_text('Review predictions')
        d.locator('details').first.click()
        expect(d).to_contain_text('Expected logging/handlers.py')
        p.screenshot(path='comparison-preview.png')
        hit('Everyday language')
        expect(d).to_contain_text('14 / 24')
        expect(d).to_contain_text('12 / 24')
        d.locator('details').first.click()
        expect(d).to_contain_text('Expected ArgumentParser')
        p.screenshot(path='everyday-preview.png')
        hit('Readiness')
        expect(d).to_contain_text('Schema 13')
        p.set_viewport_size(dict(width=390,height=850))
        assert d.evaluate('d=>d.scrollWidth<=d.clientWidth+1')
        assert not errors,errors
        print('Validation browser checks passed')
    finally:
        server.shutdown()
        server.server_close()
        writer.close()



