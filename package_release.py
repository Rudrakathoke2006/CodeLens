from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
import os
os.chdir(Path(__file__).parent)
import subprocess,sys,tempfile
with tempfile.TemporaryDirectory() as folder:
    subprocess.run([sys.executable,'export.py','demo','Phase25-demo.html','--stages'],check=True,env=dict(os.environ,CODELENS_DATA=folder))
runtime = [str(x.as_posix()) for x in Path('vendor').rglob('*') if x.is_file() and '__pycache__' not in x.parts] + ['baseline25.json','results25.json','transfer-old25.json','transfer-new25.json','scope24.py','baseline24.json','results24.json','baseline23.json','results23.json','transfer-old23.json','transfer-new23.json','baseline22.json','results22.json','verify21.py','baseline21.json','results21.json','semantic20.py','baseline20.json','local20.json','minilm20.json','results19.json','baseline19.json','describe19.py','holdout18.json','results17.json','terminal17.py','rank17.py','external-results.json','connect16.py','native15.py','grounded15.py','accuracy15.json','local14.py','proof.html','validation.json','pulse.html','agent_mcp.py','coach.py','reason.js','reason.html','study.js','study.html','performance.py','lab.html','workspace.js','workspace.css','rag.py','ask.js','ask.css','requirements-engine.js','requirements-view.js','requirements-view.css','presentation.py','knowledge.json','ranking.js','recommendations.js','recommendations.css','architecture.py','engine.py','live.py','activity.py','observe.py','dashboard.html']
vsix='CodeLens-0.25.0.vsix'
import shutil
tool=Path('../vsce18/node_modules/@vscode/vsce/vsce').resolve()
with tempfile.TemporaryDirectory() as temp:
    root=Path(temp)
    for entry in runtime+['THIRD-PARTY.txt','extension/extension.js','extension/sidebar.js','extension/package.json','extension/README.md','extension/CHANGELOG.md']:
        dst=root/entry.removeprefix('extension/')
        dst.parent.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(entry,dst)
    (root/'.vscodeignore').write_text('**/__pycache__/**\n**/.env*\n**/*.sqlite\n**/*.pyc\n')
    subprocess.run(['node',str(tool),'package','--no-dependencies','--skip-license','--target','win32-x64','--out',str(Path(vsix).resolve())],cwd=root,check=True)
    with ZipFile(vsix) as archive:
        missing=[f for f in runtime if 'extension/'+f not in archive.namelist()]
        if missing:raise RuntimeError(missing)
with ZipFile('../CodeLens-Phase25.zip','w',ZIP_DEFLATED) as z:
    for name in [p.as_posix() for p in Path('studio').iterdir() if p.is_file()]+runtime+[vsix,'PHASE25.md','evaluate25.py','unseen25.py','unseen-old25.json','unseen-new25.json','transfer25.py','publish25.py','test_phase25.py','paths-preview.png','PHASE24.md','evaluate24.py','transfer24.py','transfer-old24.json','transfer-new24.json','publish24.py','test_phase24.py','scope-preview.png','PHASE23.md','evaluate23.py','transfer23.py','prior23.json','publish23.py','test_phase23.py','transfer-preview.png','PHASE22.md','evaluate22.py','publish22.py','test_phase22.py','everyday-preview.png','PHASE21.md','evaluate21.py','publish21.py','test_phase21.py','comparison-preview.png','PHASE20.md','evaluate20.py','publish20.py','test_phase20.py','unfamiliar-preview.png','PHASE19.md','evaluate19.py','test_phase19.py','rag18.snapshot','publish19.py','description-preview.png','extension/README.md','extension/CHANGELOG.md','holdout18.py','review18.py','test_phase18.py','heldout-preview.png','PHASE18.md','PHASE17.md','bench17.py','scale-preview.png','stress17.json','engine16.snapshot','live16.snapshot','rag16.snapshot','test_phase17.py','PHASE16.md','CodeLens-Report.docx','CodeLens-Report.pdf','external-preview.png','test_external16.py','external16.py','PHASE15.md','test_native15.py','measure15.py','PHASE14.md','test_release14.py','verify_ai.py','host_probe.py','ai-results.json','model_setup.py','validation13.json','PHASE13.md','RESEARCH.md','VIVA.md','validation-preview.png','accept_host.py','maintenance.py','validate13.py','eval_rank.cjs','test_validation.py','check_validation.py','Dockerfile','compose.yaml','.dockerignore','.github/workflows/validate.yml','PHASE12.md','test_pulse.py','check_pulse.py','pulse-preview.png','PHASE11.md','test_coach.py','test_reason.cjs','check_reason.py','reason-preview.png','PHASE10.md','test_study.cjs','check_study.py','study-preview.png','PHASE9.md','test_performance.py','check_lab.py','prometheus.yml','grafana.json','performance-preview.png','PHASE8.md','check_studio.py','workspace-preview.png','schema-preview.png','spatial-preview.png','mobile-preview.png','test_sidebar.cjs','THIRD-PARTY.txt','extension/extension.js','extension/sidebar.js','extension/package.json','demo/payments.py','demo/schema.sql','demo/account.py','PHASE7.md','ask-preview.png','test_rag.py','benchmark.py','benchmark-example.json','PHASE6.md','example-SRS.txt','requirements-preview.png','test_requirements.js','PHASE5.md','Phase25-demo.html','recommendations-preview.png','test_ranking.js','PHASE4.md','agent-preview.png','test_agents.py','PHASE3.md','test_phase3.py','demo/Ledger.kt','demo/gateway.ts','demo/audit.js','demo/Accounts.java','preview.png','check_ui.py','PHASE2.md','requirements.txt',
                          'README.md','GUIDE.md','test_live.py','test_bridge.py','package_release.py',
                          'decision-note/SKILL.md','Start-CodeLens.cmd','export.py','.gitignore']:
        z.write(name,'CodeLens/'+name)
for name in [vsix,'../CodeLens-Phase25.zip']:
    with ZipFile(name) as z:
        assert z.testzip() is None
        assert len(z.namelist())==len(set(z.namelist()))
        prefix='extension/' if name==vsix else 'CodeLens/'
        for f in ('baseline23.json','results23.json','transfer-old23.json','transfer-new23.json'):
            if prefix+f not in z.namelist():raise RuntimeError('Missing '+f)
        print(name,len(z.namelist()))




