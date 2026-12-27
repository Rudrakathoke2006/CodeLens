// Pure functions shared by the live UI, exported HTML and Node tests.
const RE=(()=>{
const topics=[
 ['Performance',/\b(latency|fast|quickly|slow|response time|p\d\d|milliseconds?|ms)\b|\dms\b/i,'Quality','Measure a percentile under a named workload.'],
 ['Capacity',/\b(scal\w+|concurrent|simultaneous|throughput|rps|requests? per|users?\b.*at once)\b|\d[\d,]*\s+users/i,'Quality','State concurrency, duration and acceptable errors.'],
 ['Availability',/\b(availability|uptime|reliable|reliability|downtime)\b/i,'Quality','Define an observation window and allowable downtime.'],
 ['Security',/\b(secure\w*|privacy|encrypt\w*|confidential\w*|protected)\b/i,'Quality','Name the protected resource, threat and forbidden outcome.'],
 ['Integrations',/\b(python|go|java|typescript|javascript|django|fastapi|express|postgres(?:ql)?|mysql|sqlite|mongodb|microservices|monolith|embedded database|server database)\b/i,'Constraint','Confirm the target runtime, deployment and versions.'],
 ['Identity',/\b(auth\w*|login|log in|sign in|register|permissions?|roles?)\b/i,'Functional','Test an allowed identity and a rejected identity.'],
 ['Payments',/\b(pay\w*|transfers?|transactions?|refunds?|ledger)\b/i,'Functional','Check success, rejection and duplicate submissions.'],
 ['Accounts',/\b(accounts?|balances?|profiles?)\b/i,'Functional','Compare the returned record with the expected owner and value.'],
 ['Reporting',/\b(reports?|export\w*|analytics|dashboard)\b/i,'Functional','Compare the generated output with a known fixture.'],
 ['Messaging',/\b(notification\w*|email\w*|messages?|background jobs?|queues?)\b/i,'Functional','Check delivery and retry behavior.'],
 ['Interface',/\b(api|endpoints?|routes?|rest|graphql)\b/i,'Functional','Specify request fields, response and failure codes.']
]
const kinds=['Functional','Quality','Constraint','Review']
const priorities=['Must','Should','Could','Excluded']
const tech=['Python','Go','Java','TypeScript','JavaScript','FastAPI','Django','Express','PostgreSQL','SQLite','MongoDB']
const names=s=>tech.filter(t=>new RegExp('\\b'+(t==='PostgreSQL'?'Postgre(?:s|SQL)':t)+'\\b','i').test(s)&&!(t==='Go'&&/\bgo (to|back|live|through)\b/i.test(s)))
const forbid=s=>/\b(must not|shall not|do not|never|exclude|without|avoid|no)\b/i.test(s)&&!/\bno (more|less|later|slower) than\b/i.test(s)
function classify(text){
 const rule=topics.find(x=>x[1].test(text))
 const [topic,,kind,test]=rule||['Other',null,'Review','Define the actor, action and expected result.']
 const priority=/\b(must not|shall not|never)\b/i.test(text)?'Must':forbid(text)?'Excluded':/\b(must|shall|require|required|mandatory|critical)\b/i.test(text)?'Must':/\b(optional|could|nice to have|may)\b/i.test(text)?'Could':'Should'
 return {text,topic,kind,priority,test}
}
function extract(prompt,previous=[],high=0){
 const items=[],seen=new Set()
 for(const m of prompt.matchAll(/[^;\n!?]+/g)){
  const segments=m[0].split(/\.(?=\s|$)|,\s*(?!\d)(?=(?:and\s+)?[a-z])|\s+(?:and|but)\s+(?=(?:must|should|could|allow|enable|support|provide|require|keep|use|send|export|create|process|be|handle|return|view|track|show|respond|scale|protect|authenticate|login|pay|transfer|[0-9]|fast|secure|reliable|p\d+)\b)/i)
  for(let piece of segments){
   const text=piece.trim().replace(/^(?:[-*•]\s*|and\s+)/i,'').trim()
   if(!text||seen.has(text.toLowerCase()))continue
   seen.add(text.toLowerCase())
   const old=previous.find(r=>r.source===text)
   items.push(old?{...old}:{...classify(text),source:text})
  }
 }
 let id=previous.reduce((n,x)=>Math.max(n,Number(x.id.slice(1))||0),high)
 return items.map(x=>x.id?x:{...x,id:'R'+String(++id).padStart(2,'0')})
}
function issues(r){
 const s=r.text,out=[]
 if(r.kind==='Review')out.push('Confirm the type and intended behavior.')
 if(/\b(fast|quickly|secure|scalable|easy|intuitive|efficient|reliable|many|several|etc)\b/i.test(s))out.push('Replace vague terms with a measurable condition.')
 if(r.topic==='Performance'&&(!/\d\s*(ms|s\b|seconds?|milliseconds?)/i.test(s)||!/\bp\d{2}\b|percentile/i.test(s)))out.push('Give a percentile and a time target with units.')
 if(r.topic==='Capacity'&&!(/\d/.test(s)&&/concurrent|simultaneous|rps|requests? per/i.test(s)))out.push('Distinguish registered users, concurrent sessions and requests per second.')
 if(r.topic==='Availability'&&(!/\d\s*%/.test(s)||!/day|month|year|week/i.test(s)))out.push('Specify a percentage and an observation window.')
 if(forbid(r.text))out.push('Confirm whether this is an exclusion or a required prohibition.')
 if(r.kind==='Constraint'&&r.topic==='Integrations'&&!names(r.text).length)out.push('Review the deployment constraint manually.')
 if(!r.test.trim())out.push('Add a verification plan.')
 if(!r.text.trim())out.push('Empty requirement.')
 return out
}
const cues={
 Payments:/payment|transfer|transaction|ledger|refund/i,Accounts:/account|balance|profile/i,
 Identity:/auth|login|verify_user|register|permission/i,Reporting:/report|export|analytics/i,Messaging:/notify|notification|email|message|queue/i
}
function evidence(r,files){
 if(r.priority==='Excluded'||forbid(r.text))return []
 const matches=[],words=new Set(r.text.toLowerCase().match(/[a-z]{4,}/g)||[])
 const named=names(r.text)
 function hit(f,line,what){matches.push({path:f.path,line,what,revision:f.revision||''})}
 for(const f of files){
  if(r.topic==='Integrations'){
   for(const name of named){
    if(name===f.language)hit(f,1,name+' file')
    for(const dep of f.imports||[])if((name==='PostgreSQL'?'psycopg':name==='SQLite'?'sqlite3':name==='MongoDB'?'pymongo':name.toLowerCase())===dep.name.split('.')[0])hit(f,dep.line,dep.name)
   }
  }
  if(r.kind!=='Functional')continue
  const test=s=>cues[r.topic]?.test(s)||s.toLowerCase().split(/[^a-z0-9]+/).some(w=>words.has(w))
  for(const a of f.routes||[])if(r.topic==='Interface'||test(a.url))hit(f,a.line,a.method+' '+a.url)
  for(const a of [...f.symbols||[],...f.tables||[]])if(test(a.name))hit(f,a.line,a.name)
  if(r.topic==='Identity')for(const a of f.routes||[])if(a.guards?.length)hit(f,a.line,'Dependency on '+a.url)
 }
 return matches
}
function evaluate(items,files,catalog){
 const rows=items.map(r=>({...r,links:evidence(r,files),questions:issues(r)}))
 const active=rows.filter(r=>r.priority!=='Excluded')
 const gaps=[]
 if(active.length){
  for(const [topic,message] of [['Identity','Who may access which resources?'],['Performance','What latency is acceptable at the target load?'],['Availability','What downtime can users tolerate?']])
   if(!active.some(r=>r.topic===topic))gaps.push(message)
  if(active.some(r=>r.topic==='Payments')&&!active.some(r=>/duplicate|idempoten|retry/i.test(r.text)))gaps.push('What happens when the same payment is submitted twice?')
 }
 const positives=active.filter(r=>!forbid(r.text))
 const techs=[...new Set(positives.flatMap(r=>names(r.text)))]
 const warnings=[]
 for(const t of techs)if(rows.some(r=>(r.priority==='Excluded'||forbid(r.text))&&names(r.text).includes(t)))warnings.push(t+' appears in both included and excluded clauses.')
 const langs=techs.filter(t=>tech.slice(0,5).includes(t))
 for(const [fw,allowed] of [['FastAPI',['Python']],['Django',['Python']],['Express',['JavaScript','TypeScript']]])
  if(techs.includes(fw)&&langs.length&&!allowed.some(t=>langs.includes(t)))warnings.push(fw+' expects '+allowed.join(' or ')+'. Check whether this is a separate service.')
 if(techs.includes('SQLite')&&active.some(r=>/concurrent writ|many writers/i.test(r.text)))warnings.push('SQLite serializes writers. Benchmark expected write contention.')
 const weights={},reasons=[]
 for(const [k,g] of Object.entries(catalog))weights[k]=g.weights.slice()
 const boosts={Payments:[['Database',0],['Architecture',3]],Accounts:[['Database',0]],Capacity:[['Language',3]],Interface:[['Framework',0]],Messaging:[['Architecture',1]]}
 for(const r of positives){
  const pairs=[...boosts[r.topic]||[]]
  if(/concurrent writ|simultaneous writ/i.test(r.text))pairs.push(['Database',2])
  if(/independent (deploy|release)/i.test(r.text))pairs.push(['Architecture',2])
  if(/admin (site|panel|dashboard)/i.test(r.text))pairs.push(['Framework',1])
  for(const [category,i] of pairs){
   const gain=Math.min(100-weights[category][i],{Must:30,Should:20,Could:10}[r.priority])
   weights[category][i]+=gain
   if(gain)reasons.push(r.id+' · '+category+' / '+catalog[category].criteria[i]+' +'+gain)
  }
 }
 const linked=active.filter(x=>x.links.length).length
 const criteria=Object.fromEntries(Object.entries(catalog).map(([key,g])=>[key,g.criteria]))
 return {criteria,rows,active,linked,coverage:active.length?100*linked/active.length:null,gaps,warnings,techs,weights,reasons}
}
function impact(before,now){
 if(!before)return []
 const result=[]
 for(const id of new Set([...before.rows,...now.rows].map(r=>r.id))){
  const a=before.rows.find(r=>r.id===id),b=now.rows.find(r=>r.id===id)
  const status=!a?'Added':!b?'Removed':JSON.stringify([a.text,a.kind,a.priority,a.test])!==JSON.stringify([b.text,b.kind,b.priority,b.test])?'Edited':JSON.stringify(a.links)!==JSON.stringify(b.links)?'Evidence changed':''
  if(status)result.push({id,status,from:a?.text||'',to:b?.text||'',paths:[...new Set([...(a?.links||[]),...(b?.links||[])].map(x=>x.path))]})
 }
 return result
}
function report(project,scan,prompt,result,changes){
 const lines=['SOFTWARE REQUIREMENTS SPECIFICATION · DRAFT',project+' / scan '+scan,'','1. User brief',prompt,'','2. Requirement register']
 for(const r of result.rows){
  lines.push('',r.id+' | '+r.kind+' | '+r.topic+' | '+r.priority,r.text,'Source: '+r.source,'Test plan: '+r.test,
   'Evidence candidates: '+(r.links.map(l=>l.path+':'+l.line+' '+l.what).join(', ')||'None'),...r.questions.map(q=>'Review: '+q))
 }
 lines.push('','3. Validation',result.linked+' of '+result.active.length+' in-scope items linked. Matching code does not prove behavior.',
  ...result.gaps,...result.warnings,'','4. Suggested raw priorities',...result.reasons,...Object.entries(result.weights).map(([k,v])=>k+' '+v.map((n,i)=>result.criteria[k][i]+' '+n).join(', ')),
  '','5. Changes since baseline',...changes.map(c=>[c.id,c.status,c.from,'→',c.to,c.paths.join(', ')].join(' ')),
  '','6. Acceptance','Owner and approval date: pending. Run the listed tests and document outcomes before sign-off.')
 return lines.join('\n')
}
return {classify,extract,issues,evidence,evaluate,impact,report,kinds,priorities}
})()
if(typeof module!=='undefined')module.exports=RE

