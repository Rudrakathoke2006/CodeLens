const Reason=(()=>{
 const api=typeof module==='undefined'?{signals,evaluateChoices,sweep}:require('./ranking.js')
 function inspect(files){
   const facts=[]
   for(const f of files){
     for(const r of f.routes||[])facts.push(['HTTP API',f.path+':'+r.line,r.method+' '+r.url])
     for(const t of f.tables||[])facts.push(['Relational schema',f.path+':'+t.line,t.name])
     for(const i of f.imports||[])if(/^(celery|bullmq|rq|kafka)(\.|$)/i.test(i.name))facts.push(['Possible background processing',f.path+':'+i.line,i.name])
   }
   return facts
 }
 function defaults(k,facts){
   const w=[30,30,20,20]
   if(k==='Database'&&facts.some(f=>f[0]==='Relational schema'))return [50,15,25,10]
   if(k==='Framework'&&facts.some(f=>f[0]==='HTTP API'))return [50,10,20,20]
   if(k==='Architecture'&&facts.some(f=>f[0].startsWith('Possible')))return [15,50,20,15]
   return w
 }
 function decide(g,w,gates,files,axis){
   const ratings=g.options.map(x=>x.ratings)
   const result=api.evaluateChoices(g,w,gates,ratings)
   const bands=api.sweep(g,w,gates,ratings,axis)
   const leader=result.leaders.length===1?result.leaders[0]:null
   const evidence=g.options.map(x=>api.signals(x,files))
   const support=leader?bands.filter(b=>b.title===leader.name).reduce((s,b)=>s+b.end-b.start+1,0):0
   return {...result,bands,evidence,leader,confidence:leader?Math.round(100*support/101):null}
 }
 function review(text,d,files){
   const s=text.toLowerCase(),alerts=[]
   const checks=[['Decision',d.leaders.some(x=>s.includes(x.name.toLowerCase()))],
    ['Trade-off',/\b(but|however|cost|tradeoff|risk|although|overhead|instead|requires|downside)\b/.test(s)],
    ['Verification',/\b(test|measure|benchmark|latency|simulate|verify|profile|load)\b/.test(s)]]
   for(const claim of text.split(/[.!?\n]+/)){
     for(const x of d.ranked)if(claim.toLowerCase().includes(x.name.toLowerCase())){
       if(x.missing.length&&/meets all|fully compatible|satisfies every/i.test(claim))alerts.push(x.name+' fails '+x.missing.join(', '))
       if(/we use|project uses|installed|we chose/i.test(claim)&&!d.evidence[x.index].length)alerts.push('No direct scan signal for '+x.name+'. Verify the claim.')
       if(/highest score|ranked first/i.test(claim)&&!d.leaders.includes(x))alerts.push(x.name+' does not lead this ranking.')
     }
   }
   for(const name of text.match(/[\w/-]+\.(?:py|ts|js|sql|kt|java)\b/gi)||[])if(!files.some(f=>f.path===name||f.path.endsWith('/'+name)))alerts.push('Unverified file '+name)
   return {checks,alerts:[...new Set(alerts)]}
 }
 return {inspect,defaults,decide,review}
})()
if(typeof module!=='undefined')module.exports=Reason
