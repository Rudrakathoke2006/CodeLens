"""Identifier-aware retrieval for declaration questions."""
import re
from functools import lru_cache
STOP=set('a an the where what which is are was does do in for of as at by from to it this that its on with class function method helper defined define declared declares declaration represents guessed'.split())-{'guessed'}

@lru_cache(8192)
def terms(text):
    split=re.sub(r'([a-z0-9])([A-Z])',r'\1 \2',text)
    def stem(w):
        w={'directory':'dir','application':'app','configuration':'config','database':'db','identifier':'id'}.get(w,w)
        if w.endswith('ed') and len(w)>5:w=w[:-2]
        if w.endswith('s') and not w.endswith('ss') and len(w)>3:w=w[:-1]
        if len(w)>4 and w.endswith('e'):w=w[:-1]
        return w
    return frozenset(stem(w) for w in re.findall('[a-z0-9]+',split.lower()) if w not in STOP)

def lookup(q,docs):
    if not re.search(r'\b(where|class|function|method|helper|declared|define)\b',q,re.I):return []
    if '/' in q or re.search(r'\b(why|used|uses|calls|imports?|routes?|tables?|endpoints?|not)\b',q,re.I):return []
    query=terms(q)
    if not query:return []
    exact=set(re.findall(r'\w+',q))-STOP
    literals=set(re.findall(r'\w+',q.lower()))-STOP
    direct=bool(re.fullmatch(r'where is [\w]+ declared\??',q,re.I)) or len(query)==1
    want_class=bool(re.search(r'\bclass\b',q,re.I))
    hits=[]
    for d in docs:
        if d['kind']!='Symbol':continue
        name=d['text'][9:]
        tokens=terms(name)
        common=len(tokens & query)
        if direct and name in exact:score=1
        elif direct and name.lower() in literals:score=.98
        elif common:score=min(.96,2*common/(len(tokens)+len(query)))
        else:continue
        if not direct and want_class and not name[:1].isupper():score*=.75
        if d.get('nested'):score*=.99
        hits.append(dict(d,score=round(score,4)))
    hits.sort(key=lambda r:(-r['score'],r['path'].count('/'),r['path'],r['line']))
    return hits[:6] if hits and hits[0]['score']>=.39 else []
