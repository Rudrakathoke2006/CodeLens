"""Compact local documentation features. Raw docstrings never enter the evidence."""
import ast,re,math,hashlib,semantic20
from collections import Counter

STOP=set('the and for are but from with which what where when does this that into about how can you will who fits description declaration function class method helper define defines return returns given using used them these those its via has have your our each should would could their any all some then than there find gets gives'.split())

def terms(text):
    text=semantic20.identifier(text)
    text=re.sub(r'\b([A-Za-z]+)(\d+)([A-Za-z]+)\b',r'\1\2 \3',text)
    for word in re.findall(r'[a-z0-9]+',text.lower()):
        if len(word)<2 or word in STOP or word in ('need','want','please','looking','locate'):continue
        word={'combines':'combine','combine':'join','merges':'join','merge':'join','convert':'transform','turn':'transform','turns':'transform','generates':'create','generate':'create','build':'create','make':'create','construct':'create','parse':'decode','deserialize':'decode','serialize':'encode','store':'save','saves':'save','runs':'run','executes':'run','execute':'run','choose':'select','selects':'select','dictionaries':'dict','dictionary':'dict','reader':'read','writer':'write','biggest':'largest','minimum':'smallest','maximum':'largest','directory':'dir','directories':'dir','exception':'error','folder':'dir','filename':'file','files':'file','creates':'create','creating':'create','creation':'create','temporary':'temp','configuration':'config','regular':'regex','insertion':'insert','b64':'base64','b32':'base32','b16':'base16'}.get(word,word)
        for suffix in ('ies','ing','ed','s'):
            if word.endswith(suffix) and len(word)-len(suffix)>=3 and not word.endswith('ss'):
                word=word[:-len(suffix)]+('y' if suffix=='ies' else '')
                break
        if len(word)>4 and word.endswith('e'):word=word[:-1]
        if len(word)>=4 and word.endswith(('gg','tt','pp','nn')):word=word[:-1]
        word={'logger':'log','logg':'log','send':'write','writ':'write','retriev':'get','fetch':'get','discard':'ignore','ignored':'ignore','collect':'gather','aggregat':'gather','protect':'shield','delay':'wait','paus':'wait','signal':'notify','synchroniz':'sync','synchronization':'sync','receiv':'read','duplicat':'copy','creat':'create'}.get(word,word)
        yield hashlib.blake2s(word.encode(),digest_size=6).hexdigest()

def index(tree,symbols):
    by_line={(s['name'],s['line']):s for s in symbols}
    for node in ast.walk(tree):
        if not isinstance(node,(ast.ClassDef,ast.FunctionDef,ast.AsyncFunctionDef)):continue
        item=by_line.get((node.name,node.lineno))
        if item is None:continue
        doc=ast.get_docstring(node,clean=False) or ''
        item['category']='class' if isinstance(node,ast.ClassDef) else 'function'
        item['docId']=semantic20.record(node.name,doc,item['category'])
        if isinstance(node,ast.ClassDef):
            bases=' '.join(n.id for n in node.bases if isinstance(n,ast.Name))
            if bases:doc+=' '+bases
        if doc:item['docKeys']=list(dict.fromkeys(terms(doc[:450])))[:40]

def lookup(q,docs):
    if not semantic20.eligible(q):return []
    query=set(terms(q))
    if not query:return []
    candidates=[]
    freq=Counter()
    for row in docs:
        if row['kind']!='Symbol':continue
        name=row['text'][9:]
        names=set(terms(name))
        words=set(row.get('docKeys',[]))|names|set(terms(row['path'].split('/')[-1][:-3]))
        hits=words & query
        freq.update(hits)
        candidates.append((row,names,words,hits))
    weights={t:1+math.log((1+len(candidates))/(1+freq[t])) for t in query}
    total=sum(w if freq[t] else .25 for t,w in sorted(weights.items()))
    ranked=[]
    for row,names,words,hits in candidates:
        if not hits:continue
        coverage=sum(weights[t] for t in sorted(hits))/total
        if coverage<.26 or len(hits)<2 and coverage<.48:continue
        # Reward rare matches, short evidence and informative identifier words.
        score=coverage*(.8+.2*len(hits)/len(words))+.25*len(names & hits)/max(1,len(names))
        score*=semantic20.preference(q,row)
        ranked.append(dict(row,score=round(score,5)))
    ranked.sort(key=lambda r:(-r['score'],r['path'],r['line']))
    return ranked[:6]
