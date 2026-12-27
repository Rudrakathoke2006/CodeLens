from pathlib import Path
import json

HERE=Path(__file__).parent

def dashboard():
    """Assemble the same self-contained document for live use and export."""
    def read(name):
        return (HERE/name).read_text(encoding='utf-8-sig')
    catalog=json.dumps(json.loads(read('knowledge.json'))).replace('<',r'\u003c')
    js='const catalog='+catalog+'\n'+read('ranking.js')+'\n'+read('recommendations.js')+'\n'+read('requirements-engine.js')+'\n'+read('requirements-view.js')+'\n'+read('ask.js')
    bundle=read('workspace.js').replace('</script',r'<\/script')
    html=read('dashboard.html').replace('</style>',read('workspace.css')+'</style>',1)
    html=html.replace('<script>', '<script>'+bundle+'</script>\n<script>',1)
    html=html.replace('</html>',read('lab.html')+'<script>'+read('study.js')+'</script>'+read('study.html')+'<script>'+read('reason.js')+'</script>'+read('reason.html')+read('pulse.html')+read('proof.html').replace('__SEARCH25__',json.dumps([json.loads(read(k+'25.json')) for k in ('baseline','results','transfer-old','transfer-new')]).replace('<',r'\u003c')).replace('__SEARCH24__',json.dumps([json.loads(read(k+'24.json')) for k in ('baseline','results')]).replace('<',r'\u003c')).replace('__SEARCH23__',json.dumps([json.loads(read(k+'23.json')) for k in ('baseline','results','transfer-old','transfer-new')]).replace('<',r'\u003c')).replace('__SEARCH22__',json.dumps([json.loads(read(k+'22.json')) for k in ('baseline','results')]).replace('<',r'\u003c')).replace('__SEARCH21__',json.dumps([json.loads(read(k+'21.json')) for k in ('baseline','results')]).replace('<',r'\u003c')).replace('__SEARCH20__',json.dumps([json.loads(read(k+'20.json')) for k in ('baseline','local','minilm')]).replace('<',r'\u003c')).replace('__SEARCH19__',json.dumps([json.loads(read(f)) for f in ('baseline19.json','results19.json')]).replace('<',r'\u003c')).replace('__HOLDOUT__',json.dumps(json.loads(read('holdout18.json'))).replace('<',r'\u003c')).replace('__SCALE__',json.dumps(json.loads(read('results17.json'))).replace('<',r'\u003c')).replace('__EXTERNAL__',json.dumps(json.loads(read('external-results.json'))).replace('<',r'\u003c')).replace('__ACCURACY__',json.dumps(json.loads(read('accuracy15.json'))).replace('<',r'\u003c')).replace('__RESULTS__',json.dumps(json.loads(read('validation.json'))).replace('<',r'\u003c'))+'</html>')
    return html.replace('</style>',read('recommendations.css')+read('requirements-view.css')+read('ask.css')+'</style>').replace('</script>\n<script>', '</script>\n<script>\n'+js+'\n',1)




