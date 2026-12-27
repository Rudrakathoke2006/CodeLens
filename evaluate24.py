"""Versioned local transfer benchmark. Never execute source files from the test corpus."""
import json,tempfile,sqlite3,ast,sys
from pathlib import Path
from contextlib import closing
import evaluate19 as prior,live,rag,holdout18
TRANSFER={
'gzip':[('open','In gzip.py, open a compressed file for reading or writing.'),('compress','In gzip.py, turn raw bytes into compressed data in memory.'),('decompress','In gzip.py, restore the original bytes from compressed input.'),('GzipFile','Which class simulates a normal file backed by gzip data?')],
'bz2':[('open','In bz2.py, get a file handle for compressed data.'),('compress','In bz2.py, compress a block of bytes in one operation.'),('decompress','In bz2.py, decode compressed bytes in memory.'),('BZ2File','Which class represents a bzip2 compressed file?')],
'lzma':[('open','In lzma.py, create a compressed file stream.'),('compress','In lzma.py, compress a bytes object.'),('decompress','In lzma.py, expand compressed data into bytes.'),('LZMAFile','Which class provides a file interface to XZ compressed data?')],
'colorsys':[('rgb_to_hsv','Convert red green blue components into hue saturation and value.'),('hsv_to_rgb','Convert hue saturation and value into red green blue components.'),('rgb_to_hls','Convert RGB components into hue lightness and saturation.'),('hls_to_rgb','Convert hue lightness saturation to RGB.')],
'statistics':[('median','Find the middle value of ordered numeric data.'),('mode','Which function finds the most common element?'),('variance','Calculate the sample variance of numeric observations.'),('stdev','Calculate sample standard deviation.')] }
def run(mode):
    rows=[]
    hashes={}
    with tempfile.TemporaryDirectory() as tmp:
        root=Path(tmp)
        for mod,cases in TRANSFER.items():
            src=prior.source(mod)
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
