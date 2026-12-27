"""Versioned local transfer benchmark. Never execute source files from the test corpus."""
import json,tempfile,sqlite3,ast,sys
from pathlib import Path
from contextlib import closing
import evaluate19 as prior,live,rag,holdout18
# Synthetic declarations deliberately lack documentation. No source is executed.
CASES={
'billing core/refunds':[
('approveCardRefund','Which helper approves a card refund?'),
('rejectCardRefund','How can I reject a card refund?'),
('refundCardFee','Where do I refund the card fee?'),
('getRefundStatus','Which method gets the refund status?'),
('cancelRequest',r'In "billing core\refunds.py", cancel a request.')],
'orders/refunds':[
('cancelRequest',r'In orders\refunds.py, cancel a request.'),
('approveOrderRefund','What approves order refunds?'),
('getOrderStatus','Which helper gets the order status?'),
('refundOrderFee','Where can I refund order fees?')],
'telemetry':[
('readHTTPHeaders','Which method reads HTTP headers?'),
('writeHTTPHeaders','How do I write HTTP headers?'),
('redactHTTPHeaders','What redacts HTTP headers?'),
('getCPUUsage','Where can I get CPU usage?'),
('resetCPUCounter','Which function resets the CPU counter?'),
('clearErrorLog','Where can I clear error logs?'),
('writeErrorLog','What writes error logs?')]}
def run(mode,caseset=CASES):
    rows=[]
    hashes={}
    with tempfile.TemporaryDirectory() as tmp:
        root=Path(tmp)
        for mod,cases in caseset.items():
            src=''.join('def '+name+'(): pass\n' for name,_ in cases).encode()
            hashes[mod]=holdout18.digest(src)
            filename=mod+'.py'
            (root/filename).parent.mkdir(parents=True,exist_ok=True)
            (root/filename).write_bytes(src)
            nodes={n.name:n.lineno for n in ast.parse(src).body if hasattr(n,'name')}
            for symbol,q in cases:rows.append(dict(name=symbol,path=filename,line=nodes[symbol],q=q))
        store=root/'store.sqlite'
        with closing(sqlite3.connect(store)) as db:live.record(db,root)
        a=rag.Assistant(store)
        for r in rows:
            result=a.run(dict(q=r['q'],scan=1,mode=mode))
            first=result['answer'].splitlines()[0]
            ref=next((v for v in result['refs'] if '['+v['ref']+']' in first),None)
            r.update(hit=bool(ref and ref['path']==r['path'] and ref['line']==r['line'] and ref['text']=='Declares '+r['name']),provider=result['provider'],returned=ref and [ref['path'],ref['line']])
    return dict(rows=rows,sources=hashes,python=sys.version.split()[0])
if __name__=='__main__':
    out=Path(sys.argv[1])
    if out.exists():raise SystemExit('Choose a new output path')
    data={mode:run(mode) for mode in ('local','minilm')}
    out.write_text(json.dumps(data,indent=2),encoding='utf8')
    print({mode:sum(x['hit'] for x in result['rows']) for mode,result in data.items()})
