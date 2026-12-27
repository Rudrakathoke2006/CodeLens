"""Compact local documentation features. Raw docstrings never enter the evidence."""
import ast,re,math,hashlib
from collections import Counter

STOP=set('the and for are but from with which what where when does this that into about how can you will who fits description declaration function class method helper define defines return returns given using used them these those its via has have your our each should would could their any all some then than there find gets gives'.split())

def terms(text):
    text=re.sub(r'([a-z0-9])([A-Z])',r'\1 \2',text)
    for word in re.findall(r'[a-z0-9]+',text.lower()):
        if len(word)<2 or word in STOP:continue
        for suffix in ('ies','ing','ed','s'):
            if word.endswith(suffix) and len(word)-len(suffix)>=3 and not word.endswith('ss'):
                word=word[:-len(suffix)]+('y' if suffix=='ies' else '')
                break
        if len(word)>4 and word.endswith('e'):word=word[:-1]
        yield hashlib.blake2s(word.encode(),digest_size=6).hexdigest()

def index(tree,symbols):
    by_line={(s['name'],s['line']):s for s in symbols}
    for node in ast.walk(tree):
        if not isinstance(node,(ast.ClassDef,ast.FunctionDef,ast.AsyncFunctionDef)):continue
        item=by_line.get((node.name,node.lineno))
        if item is None:continue
        doc=ast.get_docstring(node,clean=False) or ''
        if doc:item['docKeys']=list(dict.fromkeys(terms(doc[:450])))[:40]

def lookup(q,docs):
    if not re.search(r'\b(declaration|function|method|class|helper|which|where|how)\b',q,re.I):return []
    if re.search(r'\b(why|not|never|without|routes?|endpoints?|imports?|tables?|calls|used)\b',q,re.I):return []
    query=set(terms(q))
    if not query:return []
    candidates=[]
    freq=Counter()
    for row in docs:
        if row['kind']!='Symbol':continue
        name=row['text'][9:]
        names=set(terms(name))
        words=set(row.get('docKeys',[]))|names
        hits=words & query
        freq.update(hits)
        candidates.append((row,names,words,hits))
    weights={t:1+math.log((1+len(candidates))/(1+freq[t])) for t in query}
    total=sum(weights.values())
    ranked=[]
    for row,names,words,hits in candidates:
        if not hits:continue
        coverage=sum(weights[t] for t in sorted(hits))/total
        if coverage<.26 or len(hits)<2 and coverage<.48:continue
        # Reward rare matches, short evidence and informative identifier words.
        score=coverage*(.8+.2*len(hits)/len(words))+.12*len(names & hits)/max(1,len(names))
        if row.get('nested'):score*=.94
        ranked.append(dict(row,score=round(score,5)))
    ranked.sort(key=lambda r:(-r['score'],r['path'],r['line']))
    return ranked[:6]
