"""Resolve explicit file constraints and directional conversions on indexed facts."""
import re

FILE=re.compile(r'\b(?:in|inside|within|from)\s+[\x60"]?((?:[\w-]+/)*[\w-]+\.(?:py|tsx?|jsx?|java|kt|sql))\b',re.I)

def scope(q,docs):
    match=FILE.search(q)
    if not match or len(FILE.findall(q))!=1:return q,docs,None
    name=match[1]
    paths={d['path'] for d in docs if d['path']==name or d['path'].endswith('/'+name)}
    if len(paths)!=1:
        reason='Ambiguous file. Include its folder.' if paths else 'No indexed facts for that file.'
        return q,[],reason
    clean=(q[:match.start()]+' '+q[match.end():]).strip(' ,."\x60')
    return clean or q,[r for r in docs if r['path'] in paths],None

def forms(phrase):
    words=[w for w in re.findall('[a-z]+',phrase.lower()) if w not in
           {'a','the','and','an','components','values','format','from','color','colour','units','please'}]
    return {'_'.join(words),''.join(w[0] for w in words)}

def conversions(q,docs):
    m=re.search(r'\b(?:convert|transform|translate)\s+(.+?)\s+(?:into|to)\s+(.+)',q,re.I)
    if not m:return []
    left,right=map(forms,m.groups())
    matches=[]
    for row in docs:
        name=row['text'].removeprefix('Declares ').lower()
        src,sep,dst=name.partition('_to_')
        if sep and src in left and dst in right and row['text'].startswith('Declares '):
            matches.append(dict(row,score=1.0))
    return matches if len(matches)==1 else []

def action(q,docs):
    """Resolve a single scoped action only if a matching declaration exists."""
    text=q.lower()
    if re.search(r'\b(not|without|never|why|or|versus|vs|and then)\b',text):return []
    verb=re.match(r'(?:please )?(\w+)\b',text)
    if not verb:return []
    name=verb[1]
    if name in ('restore','decode','expand','unpack') and re.search(r'\bcompressed\b',text):
        name='decompress'
    elif name in ('create','get','read') and re.search(r'\bfile (?:stream|handle)\b',text):
        name='open'
    elif name in {'a','the','in','is','how','what','where','which','can','do'}:return []
    hits=[dict(row,score=1.0) for row in docs if row['text']=='Declares '+name]
    return hits if len(hits)==1 else []
