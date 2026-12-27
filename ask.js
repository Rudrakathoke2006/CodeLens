const qa={q:'Where is PostgreSQL used?',mode:'local',model:'extract',limit:1200,status:null,busy:false,result:null}
function snapshotAnswer(row,q){
 const words=q.toLowerCase().replace(/postgres(ql)?/g,'psycopg').split(/[^a-z0-9]+/).filter(w=>w.length>2&&!['what','the','how','where','which','used','does'].includes(w))
 const refs=[]
 for(const f of row.files){
  for(const [kind,items] of Object.entries({Import:f.imports,Symbol:f.symbols,Route:f.routes,Table:f.tables,Call:f.calls})){
   for(const i of items||[]){
    const text=i.name||i.url||i.target
    if(text&&words.some(w=>text.toLowerCase().includes(w))&&refs.length<5)
     refs.push({kind,text,path:f.path,line:i.line,ref:'E'+(refs.length+1)})
   }
  }
 }
 return {scan:row.id,refs,alerts:[],mode:'Snapshot keywords',provider:'Extractive',answer:refs.map(r=>r.kind+' · '+r.text+' ['+r.ref+']').join('\n')||'No matching declarations in this snapshot.',input:0,output:0,reported:0,unknown:0}
}
async function askService(body){
 const r=await fetch('/ask',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)})
 if(!r.ok)throw Error('Request declined')
 return r.json()
}
function assistantView(row,bar){
 const file=location.protocol==='file:'
 const root=add(body,'div','','askGrid'),left=add(root,'div','','askMain'),side=add(root,'div','','askSide')
 add(bar,'small',file?'Offline snapshot':'Local workspace · scan '+row.id)
 const compose=add(left,'div','','composer')
 add(compose,'small','01  /  Ask about this build')
 const question=add(compose,'textarea',qa.q);question.ariaLabel='Project question';question.maxLength=500
 question.placeholder='Ask about an import, endpoint, function or table…'
 question.oninput=()=>{qa.q=question.value}
 const lower=add(compose,'div','','row')
 add(lower,'span',file?'Keyword search · no backend':'Answers use selected scan metadata')
 const send=btn(lower,qa.busy?'Searching…':'Ask CodeLens  ↗',()=>run('ask'),'askSend')
 const prompts=add(left,'div','','askPrompts')
 for(const q of ['Which payment routes exist?','Where is authentication used?','Which SQL tables exist?'])
  btn(prompts,q,()=>{qa.q=question.value=q;run('ask')})
 const result=add(left,'div','','answers')
 add(side,'small','Inference settings')
 const status=qa.status||{}
 function menu(title,key,choices){
  add(side,'label',title)
  const s=add(side,'select');s.ariaLabel=title
  for(const [v,n] of choices){const o=add(s,'option',n);o.value=v}
  s.value=qa[key];if(s.selectedIndex<0){s.selectedIndex=0;qa[key]=s.value}
  s.onchange=()=>qa[key]=s.value
  return s
 }
 if(!file){
  menu('Retrieval','mode',[['local','Built-in · CPU'],['minilm','MiniLM · local cache'],...(status.models||[]).filter(m=>/embed/i.test(m)).map(m=>[m,m])])
  menu('Answer engine','model',[['extract','Evidence only'],...(status.models||[]).filter(m=>!/embed/i.test(m)).map(m=>[m,m]),...(status.cloud?[['cloud','OpenAI · explicit approval']]:[])])
  menu('Context budget','limit',[[600,'Compact · 600 characters'],[1200,'Balanced · 1,200 characters'],[2400,'Extended · 2,400 characters']])
  const device=add(side,'div','','machine')
  add(device,'small','Hardware guide')
  add(device,'h3',qa.status?(status.free??'Unknown')+' GiB free · '+status.threads+' threads':'Checking local runtime…')
  add(device,'p',qa.status?'Local models found: '+status.models.length:'Looking for Ollama on loopback.')
  const pick=status.recommended||'extract'
  add(device,'p','Memory estimate only. Check model type and VRAM yourself.')
  btn(device,'Use '+(pick==='extract'?'evidence only':pick),()=>{qa.model=pick;draw()})
  btn(side,'Refresh models',()=>{qa.status=null;draw()})
  btn(side,'Run 3 local trials',()=>run('benchmark'),'on')
  if(!qa.status&&!qa.loading){
   qa.loading=true
   askService({action:'status'}).then(x=>{qa.status=x}).catch(()=>{qa.status={models:[],threads:'?',recommended:'extract'}}).finally(()=>{
    qa.loading=false
    if(tab===11&&!qa.busy&&document.activeElement!==question)draw()
   })
  }
 }else add(side,'p','Start live.py to enable vector search, model selection, caching and benchmarks.')
 add(side,'small','Data boundaries')
 add(side,'p','Questions stay local unless you approve a cloud request. References point to static facts. Check the code before trusting a conclusion.')
 function show(){
  result.replaceChildren()
  const a=qa.result
  if(qa.busy){add(result,'h3','Retrieving evidence…');return}
  if(!a||a.scan!==row.id){add(result,'h3','Trace the answer to its source');add(result,'p','Ask a specific question above. A new scan needs a fresh query.');return}
  if(a.error){add(result,'p',a.error);return}
  const top=add(result,'div','','row')
  add(top,'small',a.provider+'  /  '+a.mode+(a.cached?'  ·  Cache hit':''))
  add(top,'small',a.ms!=null?a.ms+' ms':'Offline')
  add(result,'h2',a.question)
  add(result,'div',a.answer,'answerText')
  if(a.provider!=='Declaration search' && a.refs?.length)add(result,'div','Check the linked source. Descriptive questions often selected the wrong declaration in held-out tests. Try the exact symbol name.','askWarning')
  for(const alert of a.alerts)add(result,'div',alert,'askWarning')
  if(a.check)add(result,'p',a.check.cited+' of '+a.check.lines+' lines with known references · '+a.check.overlap+' with term overlap. Verify meaning manually.')
  if(a.rejected)add(result,'p','Rejected references: '+[...a.rejected.invalid,...a.rejected.missing].join(', ').slice(0,120))
  const metrics=add(result,'div','','askStats')
  for(const [title,n] of [['Input tokens',a.input],['Output tokens',a.output],['Context chars',a.characters],['Reported total',a.reported]]){
   const stat=add(metrics,'div');add(stat,'small',title);add(stat,'b',n??'—')
  }
  add(result,'p','Generation tokens this server session. Does not include embedding or IDE usage. Unknown calls: '+a.unknown)
  if(a.bench){
   add(result,'h3','Median · '+a.bench.median+' ms')
   a.bench.runs.forEach((t,i)=>{
    const r=add(result,'div','','row trial')
    add(r,'span','Trial '+(i+1)+' · '+t.provider+' / '+t.mode)
    add(r,'b',t.ms+' ms'+(t.speed?' · '+t.speed+' tokens/s':''))
   })
  }
  add(result,'h3','Retrieved evidence · '+a.refs.length)
  for(const r of a.refs){
   const card=btn(result,'',()=>visit(r.path),'evidenceCard')
   add(card,'b',r.ref);const info=add(card,'div');add(info,'strong',r.text);add(info,'p',r.path+' · L'+r.line)
   add(card,'small',r.score!=null?r.score.toFixed(3):r.kind)
  }
 }
 async function run(action){
  if(qa.busy||!qa.q.trim())return
  const opts={scan:row.id,q:qa.q.trim(),model:qa.model,mode:qa.mode,limit:Number(qa.limit),action}
  qa.busy=true;send.disabled=true;show()
  try{
   if(opts.model==='cloud'){
    if(action==='benchmark')throw Error('Cloud benchmark disabled. Select a local engine.')
    const p=await askService({...opts,action:'preview'})
    if(!p.count)throw Error('No references to send. Use evidence only.')
    if(!confirm('Send the following question and project metadata to OpenAI? API charges may apply.\n\n'+p.preview))throw Error('Cancelled. Nothing sent.')
    opts.approval=p.approval
   }
   const answer=file?snapshotAnswer(row,opts.q):await askService(opts)
   qa.result=answer.runs?{...answer.runs.at(-1),bench:answer}:answer
   qa.result.question=opts.q
  }catch(e){qa.result={error:e.message,scan:row.id}}
  finally{qa.busy=false;if(tab===11)draw()}
 }
 question.onkeydown=e=>{if(e.key==='Enter'&&(e.ctrlKey||e.metaKey))run('ask')}
 show()
}

