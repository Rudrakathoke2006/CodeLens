"""Bounded process-local index of Python descriptions for optional MiniLM retrieval."""
import re,hashlib,threading
from collections import OrderedDict

lock=threading.RLock()
texts=OrderedDict()
vectors=OrderedDict()
LIMIT=4096

def remember(cache,k,v):
    cache[k]=v
    cache.move_to_end(k)
    if len(cache)>LIMIT:cache.popitem(last=False)

def identifier(name):
    return re.sub(r'([A-Z]+)([A-Z][a-z])',r'\1 \2',re.sub(r'([a-z0-9])([A-Z])',r'\1 \2',name.replace('_',' ')))

def preference(q,row):
    # Explicit type words refer to the expected kind of declaration.
    s=q.lower()
    kind=row.get('category')
    score=1.
    if re.search(r'\b(class|exception)\b',s) and kind=='function':score*=.35
    if re.search(r'\b(function|method)\b',s) and kind=='class':score*=.45
    if row.get('nested') and 'method' not in s:score*=.65
    if row['text'][9:].startswith('_') and 'private' not in s:score*=.55
    if re.search(r'\b(class|exception)\b',s) and kind=='class':
        words=set(identifier(row['text'][9:]).lower().split())
        if words & set(re.findall(r'[a-z]+',s)):score*=1.09
    return score

def record(name,doc,kind=''):
    label=identifier(name)
    text=kind+' '+label+' . '+(' '.join(doc[:280].split()))
    key=hashlib.sha256(text.encode('utf8','replace')).hexdigest()
    with lock:remember(texts,key,text)
    return key

def eligible(q):
    # Preserve usage, rationale, API, negation and database queries.
    if re.search(r'\b(why|not|never|without|routes?|endpoints?|imports?|tables?|schema|dependencies|sql)\b|(?:^|\s)/\w',q,re.I):
        return False
    if re.search(r'\b(who calls|what calls|where .* (used|called)|callers? of|references to)\b',q,re.I):
        return False
    return bool(re.search(r'\b(function|class|method|helper|declaration|which|how|where|what|find|locate|decorator|exception)\b',q,re.I) or len(re.findall(r'\b\w+\b',q))>=4)

def search(q,docs,lexical,encoder):
    rows=[r for r in docs if r.get('docId')]
    if not rows:return [],None
    if len(rows)>LIMIT:return [],'Semantic capacity exceeded. Using lexical search.'
    with lock:
        if any(r['docId'] not in texts for r in rows):
            return [],'Documentation no longer in memory. Using lexical search.'
        inputs={r['docId']:texts[r['docId']] for r in rows}
        pool={k:vectors[k] for k in inputs if k in vectors}
    missing=[key for key in inputs if key not in pool]
    model=encoder()
    for offset in range(0,len(missing),64):
        keys=missing[offset:offset+64]
        batch=model.encode([inputs[k] for k in keys],normalize_embeddings=True,show_progress_bar=False)
        with lock:
            for k,v in zip(keys,batch):
                pool[k]=v
                remember(vectors,k,v)
    query=model.encode([q],normalize_embeddings=True,show_progress_bar=False)[0]
    scores={(r['path'],r['line']):r['score'] for r in lexical}
    ranks=[]
    for row in rows:
        sim=float(query @ pool[row['docId']])
        if sim<.24:continue
        score=.68*sim*preference(q,row)+.32*scores.get((row['path'],row['line']),0)
        ranks.append(dict(row,score=round(score,5)))
    return sorted(ranks,key=lambda r:(-r['score'],r['path'],r['line']))[:6],None
