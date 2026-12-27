const Study=(()=>{
 const day=86400000
 function deck(files){
   const cards=[]
   for(const f of files){
     const add=(topic,item,fact,question,why,trade)=>{
       if(!fact)return
       const id=JSON.stringify([f.path,f.revision,topic,item.line,fact])
       cards.push({id,topic,path:f.path,line:item.line||1,fact,question,why,trade})
     }
     for(const r of f.routes.slice(0,5))add('API',r,r.method+' '+r.url,'Which endpoint is declared','A route maps an HTTP method and path to application logic. Check input validation and the handler before describing its effects.',0)
     for(const t of (f.tables||[]).slice(0,5))add('Data',t,t.name,'Which table is defined','Check its fields ('+t.fields.map(x=>x.name).join(', ')+') and constraints before assuming uniqueness.',1)
     for(const m of f.imports.slice(0,5))add('Dependencies',m,m.name,'Which dependency is imported',m.target?'Follow the import to '+m.target+'. Check how the caller uses it.':'The analyzer did not resolve a local target. Check the package manifest and call sites.',2)
     for(const s of f.symbols.slice(0,5))add('Code',s,s.name,'Which symbol is declared','Read its inputs, outputs and side effects. Look for a test that exercises its failure path.',3)
     if(f.language)add('Language',{line:1},f.language,'Which language was detected','Check the syntax and build configuration. The language alone cannot establish the author’s motivation.',4)
   }
   const unique=Array.from(new Map(cards.map(c=>[c.id,c])).values())
   const groups=new Map()
   for(const card of unique){
     const key=JSON.stringify([card.path,card.topic,card.line])
     if(!groups.has(key))groups.set(key,[])
     groups.get(key).push(card)
   }
   for(const group of groups.values())if(group.length>1)group.forEach((card,i)=>{
     card.question+=' (detected item '+(i+1)+' of '+group.length+')'
   })
   return unique
 }
 const comparisons=[
 ['REST or GraphQL','Clients need different field sets in one request. Which approach provides a typed query language for selecting fields?','GraphQL','REST','GraphQL supports field selection but needs query cost controls. REST can simplify HTTP caching.'],
 ['PostgreSQL or SQLite','Which is the natural fit for many concurrent writers across application servers?','PostgreSQL','SQLite','PostgreSQL offers a client/server concurrency model. SQLite is simple for embedded workloads with modest write contention.'],
 ['Library or service','Which choice allows independent deployment across runtimes?','Network service','Linked library','A service adds network and operational costs. A library usually avoids a network hop.'],
 ['Unit or integration test','Which test checks whether a real database and repository work together?','Integration test','Isolated unit test','Integration tests cover boundaries. Unit tests often isolate failures faster.'],
 ['TypeScript or JavaScript','Which includes static type checking in its standard compiler?','TypeScript','JavaScript','TypeScript detects many errors before execution. Runtime input validation is still needed.']]
 function record(prev,passed,now=Date.now()){
   const streak=passed?(prev?.streak||0)+1:0
   return {n:(prev?.n||0)+1,ok:(prev?.ok||0)+Number(passed),streak,due:now+(passed?[1,3,7,14,30][Math.min(4,streak-1)]*day:600000)}
 }
 function path(cards,state,now=Date.now()){
   const rank=c=>!state[c.id]?1:state[c.id].due<=now?0:2
   return [...cards].sort((a,b)=>rank(a)-rank(b)||(state[a.id]?.due||0)-(state[b.id]?.due||0))
 }
 function stats(cards,state){
   let n=0,ok=0,seen=0,gaps=0,due=0
   for(const c of cards){
     const s=state[c.id]
     if(s){n+=s.n;ok+=s.ok;seen++;if(!s.streak)gaps++;if(s.due<=Date.now())due++}
   }
   return {total:cards.length,n,ok,seen,gaps,due,score:n?Math.round(100*ok/n):null}
 }
 return {deck,comparisons,record,path,stats}
})()
if(typeof module!=='undefined')module.exports=Study
